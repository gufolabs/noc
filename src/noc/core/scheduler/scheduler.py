# ----------------------------------------------------------------------
# Scheduler Job Class
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import asyncio
import datetime as dt
import logging
import random
import threading
import time
from time import perf_counter

# Third-party modules
import pymongo.errors
from gufo.loader import ImportPathResolver
from pymongo import IndexModel

# NOC modules
from noc.config import config
from noc.core.mongo.connection import get_db
from noc.core.perf import metrics
from noc.core.threadpool import ThreadPoolExecutor

from .intent import IntentStorage
from .job import Job

get_job_handler = ImportPathResolver[type[Job]]()

# CallJob documents legitimately share (jcls, key) with different arguments,
# so they are excluded from the unique index.
# Mirrors noc.core.defer.DEFAULT_JOB_CLASS
CALLJOB_JCLS = "noc.core.scheduler.calljob.CallJob"


class Scheduler:
    COLLECTION_BASE = "schedules."

    SUBMIT_THRESHOLD_FACTOR = config.scheduler.submit_threshold_factor
    MAX_CHUNK_FACTOR = config.scheduler.max_chunk_factor
    UPDATES_PER_CHECK = config.scheduler.updates_per_check

    CACHE_DEFAULT_TTL = config.scheduler.cache_default_ttl

    def __init__(
        self,
        name,
        pool=None,
        reset_running: bool = False,
        max_threads: int = 5,
        check_time: int = 1000,
        submit_threshold=None,
        max_chunk=None,
        filter=None,
        service=None,
        sample: int = 0,
        ignore_import_errors: bool = False,
    ) -> None:
        """
        Create scheduler.

        Args:
            name: Unique scheduler name
            pool: Pool name, if run in pooled mode
            reset_running: Reset all running jobs to
            wait state on start
            max_threads: Thread executor threads
            check_time: time in milliseconds to check for new jobs
            max_chunk: Maximum amount of jobs which can be submitted
            at one step
            submit_threshold: Maximal executor queue length
            when submitting of next chunk is allowed
            filter: Additional filter to be applied to
            pending jobs
            sample: Tracing sample rate. 0 - do not sample,
           1 - sample every job
           N > 1 - sample very Nth job
            ignore_import_error: Do not remove job if caused import error.
        """
        self.logger = logging.getLogger(f"scheduler.{name}")
        self.name = name
        self.collection_name = self.COLLECTION_BASE + self.name
        self.pool: str | None = pool
        if pool:
            self.collection_name += f".{pool}"
        self.to_reset_running = reset_running
        self.running_groups: set[str] = set()
        self.collection = None
        self.pending = IntentStorage()
        self.max_threads = max_threads
        self.executor: ThreadPoolExecutor | None = None
        self.scheduler_task: asyncio.Task[None] | None = None
        self.run_callback = None
        self.check_time = check_time
        self.read_ahead_interval = dt.timedelta(milliseconds=check_time)
        if submit_threshold:
            self.submit_threshold = submit_threshold
        else:
            self.submit_threshold = max(self.max_threads // self.SUBMIT_THRESHOLD_FACTOR, 1)
        if max_chunk:
            self.max_chunk = max_chunk
        else:
            self.max_chunk = max(self.max_threads // self.MAX_CHUNK_FACTOR, 2)
        self.filter = filter
        self.to_shutdown = False
        self.min_sleep = float(check_time) / self.UPDATES_PER_CHECK / 1000.0
        self.jobs_burst: list[Job] = []
        self.cache = None
        self.cache_lock = threading.Lock()
        self.cache_set_ops: dict[str, dict[str, object]] = {}
        self.service = service
        if self.service:
            self.scheduler_id = (
                f"{self.service.service_id}[{self.service.address}:{self.service.port}]"
            )
        else:
            self.scheduler_id = "standalone scheduler"
        self.sample = sample
        self.ignore_import_errors = ignore_import_errors

    def get_cache(self):
        with self.cache_lock:
            if not self.cache:
                # NOC modules
                from noc.core.cache.base import cache

                self.cache = cache
            return self.cache

    def run(self) -> None:
        """
        Run scheduler. Common usage

        scheduler.run()
        """
        reset_statuses = []
        if self.to_reset_running:
            reset_statuses.append(Job.S_RUN)
        if self.ignore_import_errors:
            reset_statuses.append(Job.S_POSTPONED)
        if reset_statuses:
            self.reset_to_waiting(reset_statuses)
        self.ensure_indexes()
        self.logger.info("Running scheduler")
        self.scheduler_task = asyncio.create_task(self.scheduler_loop())
        self.scheduler_task.add_done_callback(
            lambda task: (
                setattr(self, "scheduler_task", None) if self.scheduler_task is task else None
            )
        )

    def get_collection(self):
        """
        Returns mongo collection instance
        """
        if self.collection is None:
            self.logger.debug("Open collection %s", self.collection_name)
            self.collection = get_db()[self.collection_name]
            self.pending.clear()
        return self.collection

    def get_executor(self) -> ThreadPoolExecutor:
        """
        Returns threadpool executor
        """
        if not self.executor:
            self.logger.debug("Run thread executor (%d threads)", self.max_threads)
            self.executor = ThreadPoolExecutor(self.max_threads, name=self.name)
        return self.executor

    def reset_to_waiting(self, statuses: list[str]) -> None:
        """
        Reset all running jobs to waiting status
        """
        self.logger.debug("Reset jobs")
        r = self.get_collection().update_many(
            self.get_query({Job.ATTR_STATUS: {"$in": statuses}}),
            {"$set": {Job.ATTR_STATUS: Job.S_WAIT}},
        )
        if r.acknowledged:
            if r.modified_count:
                self.logger.info("Reset: %d", r.modified_count)
            else:
                self.logger.info("Nothing to reset")
        else:
            self.logger.info("Failed to reset jobs")

    def suspend_keys(self, keys: list[int], suspend: bool = True) -> None:
        self.logger.debug("Suspend jobs")
        r = self.get_collection().update_many(
            self.get_query({Job.ATTR_KEY: {"$in": keys}}),
            {"$set": {Job.ATTR_STATUS: Job.S_SUSPEND if suspend else Job.S_WAIT}},
        )
        if r.acknowledged:
            if r.modified_count:
                self.logger.info("Suspend: %d", r.modified_count)
            else:
                self.logger.info("Nothing to suspend")
        else:
            self.logger.info("Failed to suspend jobs")

    def ensure_indexes(self) -> None:
        """
        Create all necessary indexes
        """
        self.logger.debug("Check indexes")
        c = self.get_collection()
        # The CallJob exclusion is expressed as a string range around
        # CALLJOB_JCLS: $ne is not supported in partialFilterExpression
        # (verified on MongoDB 9.0). Jobs without a key field are excluded:
        # they are corrupt and are not protected by the unique constraint.
        unique_jcls_key = IndexModel(
            [(Job.ATTR_CLASS, 1), (Job.ATTR_KEY, 1)],
            unique=True,
            partialFilterExpression={
                "$and": [
                    {
                        "$or": [
                            {Job.ATTR_CLASS: {"$lt": CALLJOB_JCLS}},
                            {Job.ATTR_CLASS: {"$gt": CALLJOB_JCLS}},
                        ]
                    },
                    {Job.ATTR_KEY: {"$exists": True}},
                ]
            },
        )
        if self.filter:
            # Distributed mode: pending jobs are fetched by (shard, ts) slot query
            ts_index = IndexModel(
                [(Job.ATTR_SHARD, 1), (Job.ATTR_TS, 1)], partialFilterExpression={"s": Job.S_WAIT}
            )
            to_drop = ("ts_1", "ts_1_shard_1", "jcls_1")
        else:
            ts_index = IndexModel([(Job.ATTR_TS, 1)], partialFilterExpression={"s": Job.S_WAIT})
            to_drop = ("ts_1_shard_1", "shard_1_ts_1", "jcls_1")
        c.create_indexes(
            [
                ts_index,
                unique_jcls_key,
                IndexModel([(Job.ATTR_KEY, 1)]),
            ]
        )
        # Mode may change between restarts: drop indexes not used by this mode
        existing = {i["name"] for i in c.list_indexes()}
        for name in to_drop:
            if name in existing:
                self.logger.info("Drop unused index %s", name)
                c.drop_index(name)
        self.logger.debug("Indexes are ready")

    def get_query(self, q):
        """
        Combine filter with query and return resulting query
        """
        if self.filter:
            qq = self.filter.copy()
            qq.update(q)
            return qq
        return q

    def scheduler_tick(self):
        """
        Process single scheduler tick
        Returns:
            Result of process single scheduler tick.
        """
        n = 0
        try:
            n = self.run_pending()
        except Exception as e:
            self.logger.error("Failed to schedule next tasks: %s", e)
            metrics[f"{self.name}_ticks_failed"] += 1
        self.apply_ops()
        return n

    def apply_ops(self) -> None:
        self.apply_bulk_ops()
        self.apply_cache_ops()

    async def scheduler_loop(self) -> None:
        """
        Primary scheduler loop
        """
        while not self.to_shutdown:
            t0 = perf_counter()
            n = 0
            executor = self.get_executor()
            if executor.may_submit():
                try:
                    n = await executor.submit(self.scheduler_tick)
                except Exception as e:
                    self.logger.error("Failed to execute scheduler tick: %s", e)
                    metrics[f"{self.name}_ticks_failed"] += 1
            else:
                # Executor pool is saturated: this cycle is missed
                metrics[f"{self.name}_ticks_skipped"] += 1
            dt = self.check_time - (perf_counter() - t0) * 1000
            if dt > 0:
                if n:
                    dt = min(dt, self.check_time / n)
                await asyncio.sleep(dt / 1000.0)
        self.apply_ops()

    def iter_pending_jobs(self, limit):
        """
        Yields pending jobs
        """
        qs = (
            self.get_collection()
            .find(
                self.get_query(
                    {
                        Job.ATTR_TS: {"$lte": dt.datetime.now() + self.read_ahead_interval},
                        Job.ATTR_STATUS: Job.S_WAIT,
                    }
                )
            )
            .limit(limit)
            .sort(Job.ATTR_TS)
        )
        try:
            for job in qs:
                job[Job.ATTR_SAMPLE] = self.sample
                try:
                    jcls = get_job_handler(job[Job.ATTR_CLASS])
                    yield jcls(self, job)
                except ImportError as e:
                    self.logger.error("Invalid job class %s", job[Job.ATTR_CLASS])
                    self.logger.error("Error: %s", e)
                    if self.ignore_import_errors:
                        self.postpone_job(job[Job.ATTR_ID])
                    else:
                        self.remove_job_by_id(job[Job.ATTR_ID])
                except Exception as e:
                    # A broken document (e.g. missing "key" field, wrong job
                    # class type) must not block the whole pending queue:
                    # quarantine it until next restart
                    self.logger.error(
                        "Poison document %s (class %s): %s, quarantining",
                        job.get(Job.ATTR_ID),
                        job.get(Job.ATTR_CLASS),
                        e,
                    )
                    metrics[f"{self.name}_poison_docs"] += 1
                    self.postpone_job(job[Job.ATTR_ID])
        except pymongo.errors.CursorNotFound:
            self.logger.info("Server cursor timed out. Waiting for next cycle")
        except pymongo.errors.OperationFailure as e:
            self.logger.error("Operation failure: %s", e)
            self.logger.error("Trying to recover")
        except pymongo.errors.AutoReconnect:
            self.logger.error("Auto-reconnect detected. Waiting for next cycle")

    def run_pending(self):
        """
        Read and launch all pending jobs
        """
        executor = self.get_executor()
        collection = self.get_collection()
        n = 0
        if not executor.may_submit():
            return 0
        jobs, self.jobs_burst = self.jobs_burst, []
        burst_ids = {j.attrs[Job.ATTR_ID] for j in jobs}
        if len(jobs) <= self.max_chunk // 2:
            jobs += [
                j
                for j in self.iter_pending_jobs(self.max_chunk)
                if j.attrs[Job.ATTR_ID] not in burst_ids
            ]
        while jobs:
            free_workers = executor.get_free_workers()
            if not free_workers:
                self.logger.info("All workers are busy. Sending %d jobs to burst", len(jobs))
                self.jobs_burst = jobs
                break
            now = dt.datetime.now()
            rl = min(sum(1 for j in jobs if j.attrs[Job.ATTR_TS] <= now), free_workers)
            rjobs, jobs = jobs[:rl], jobs[rl:]
            if rjobs:
                jids = [j.attrs[Job.ATTR_ID] for j in rjobs]
                self.logger.debug(
                    "update({_id: {$in: %s}, %s: '%s'}, {$set: {%s: '%s'}})",
                    jids,
                    Job.ATTR_STATUS,
                    Job.S_WAIT,
                    Job.ATTR_STATUS,
                    Job.S_RUN,
                )
                r = collection.update_many(
                    {"_id": {"$in": jids}, Job.ATTR_STATUS: Job.S_WAIT},
                    {"$set": {Job.ATTR_STATUS: Job.S_RUN}},
                )
                if not r.acknowledged:
                    # Write state unknown: do not run jobs we could not claim, to avoid
                    # double execution (job may still be "W" in database)
                    self.logger.error("Failed to claim %d jobs: write unacknowledged", len(jids))
                    metrics[f"{self.name}_jobs_claim_failed"] += 1
                    rjobs = []
                elif r.modified_count < len(jids):
                    # Some jobs changed status between fetch and claim (e.g. suspended
                    # or removed by operator); run only the ones we actually claimed
                    status = {
                        d[Job.ATTR_ID]: d[Job.ATTR_STATUS]
                        for d in collection.find({"_id": {"$in": jids}}, {Job.ATTR_STATUS: 1})
                    }
                    unclaimed = [j for j in rjobs if status.get(j.attrs[Job.ATTR_ID]) != Job.S_RUN]
                    if unclaimed:
                        self.logger.warning(
                            "Skipped %d unclaimed jobs (status changed before claim)",
                            len(unclaimed),
                        )
                    rjobs = [j for j in rjobs if status.get(j.attrs[Job.ATTR_ID]) == Job.S_RUN]
                if rjobs:
                    # Fetch contexts
                    # version -> key -> job
                    cjobs = {}
                    for j in rjobs:
                        if not j.context_version:
                            continue
                        if j.context_version not in cjobs:
                            cjobs[j.context_version] = {}
                        cjobs[j.context_version][j.get_context_cache_key()] = j
                    if cjobs:
                        for v in cjobs:
                            try:
                                ctx = self.get_cache().get_many(cjobs[v], version=v) or {}
                            except Exception as e:
                                self.logger.error("Failed to restore context: %s", e)
                                ctx = {}
                            for k in cjobs[v]:
                                cjobs[v][k].load_context(ctx.get(k, {}))
                    for job in rjobs:
                        if job.is_retries_exceeded():
                            metrics[f"{self.name}_jobs_retries_exceeded"] += 1
                        lag = int((now - job.attrs[Job.ATTR_TS]).total_seconds())
                        if lag > 0:
                            metrics[f"{self.name}_jobs_lagged"] += 1
                            metrics[f"{self.name}_jobs_lag_seconds"] += lag
                        in_label = None
                        if config.features.forensic:
                            in_label = f"{job.attrs[Job.ATTR_CLASS]}:{job.attrs[Job.ATTR_KEY]}"
                        executor.submit(job.run, _in_label=in_label)
                        metrics[f"{self.name}_jobs_started"] += 1
                        n += 1
            if jobs:
                # Wait for next job within check_interval
                njts = jobs[0].attrs[Job.ATTR_TS]
                now = dt.datetime.now()
                if njts > now:
                    delta = njts - now
                    to_sleep = max(
                        (delta.microseconds + delta.seconds * 1000000.0) / 1000000.0, self.min_sleep
                    )
                    time.sleep(to_sleep)
        return n

    def apply_bulk_ops(self) -> None:
        ops = self.pending.drain()
        if not ops:
            return  # Nothing to apply
        t0 = perf_counter()
        try:
            r = self.get_collection().bulk_write(ops)
            dt = perf_counter() - t0
            self.logger.info(
                "%d bulk operations complete in %dms: inserted=%d, updated=%d, removed=%d",
                len(ops),
                int(dt * 1000),
                r.inserted_count,
                r.modified_count,
                r.deleted_count,
            )
        except pymongo.errors.BulkWriteError as e:
            self.logger.error("Cannot apply bulk operations: %s [%s]", e.details, e.code)
            metrics[f"{self.name}_bulk_failed"] += 1
            return
        except Exception as e:
            self.logger.error("Cannot apply bulk operations: %s", e)
            metrics[f"{self.name}_bulk_failed"] += 1
            return

    def remove_job(self, jcls, key=None) -> None:
        """
        Remove job from schedule
        """
        self.logger.info("Remove job %s(%s)", jcls, key)
        self.get_collection().delete_many({Job.ATTR_CLASS: jcls, Job.ATTR_KEY: key})

    def remove_job_by_id(self, jid) -> None:
        """
        Remove job from schedule
        """
        self.logger.info("Remove job: %s", jid)
        self.pending.delete(jid)

    def postpone_job(self, jid: str) -> None:
        """
        Postpone job execution until next restart.
        """
        self.logger.info("Postpoing job until restart: %s", jid)
        self.pending.postpone(jid)

    def submit(
        self,
        jcls,
        key=None,
        data=None,
        ts=None,
        delta=None,
        keep_ts: bool = False,
        max_runs=None,
        shard=None,
    ) -> None:
        """
        Submit new job or adjust existing one
        Args:
            jcls: Job class name
            key: Job key
            data: Job data (will be passed as handler's arguments)
            ts: Set next run time (datetime)
            delta: Set next run time after delta seconds
            keep_ts: Do not touch timestamp of existing jobs,
            set timestamp only for created jobs
            max_runs: Limit maximum runs attempts
            shard: Shard number for job
        """
        now = dt.datetime.now()
        data = data or {}
        set_op = {}
        iset_op = {
            Job.ATTR_STATUS: Job.S_WAIT,
            Job.ATTR_RUNS: 0,
            Job.ATTR_FAULTS: 0,
            Job.ATTR_OFFSET: random.random(),
        }
        if max_runs is not None:
            iset_op[Job.ATTR_MAX_RUNS] = max_runs
        if ts:
            set_op[Job.ATTR_TS] = ts
        elif delta:
            set_op[Job.ATTR_TS] = now + dt.timedelta(seconds=delta)
        else:
            set_op[Job.ATTR_TS] = now
        if keep_ts:
            iset_op[Job.ATTR_TS] = set_op.pop(Job.ATTR_TS)
        if data:
            set_op[Job.ATTR_DATA] = data
        if shard is not None:
            set_op[Job.ATTR_SHARD] = shard
        q = {Job.ATTR_CLASS: jcls, Job.ATTR_KEY: key}
        op = {"$setOnInsert": iset_op}
        if set_op:
            op["$set"] = set_op
        self.logger.info(
            "Submit job %s(%s, %s) at %s",
            jcls,
            key,
            data,
            set_op.get(Job.ATTR_TS) or iset_op.get(Job.ATTR_TS),
        )
        self.logger.debug("update(%s, %s, upsert=True)", q, op)
        self.get_collection().update_many(q, op, upsert=True)

    def set_next_run(
        self,
        jid,
        status=None,
        ts=None,
        delta=None,
        duration=None,
        context=None,
        context_version=None,
        context_key=None,
    ) -> None:
        """
        Reschedule job and set next run time
        Args:
            jid: Job id
            status: Register run status
            ts: Set next run time (datetime)
            delta: Set next run time after delta seconds
            duration: Set last run duration (in seconds)
            context_version: Job context format version
            context: Stored job context
            context_key: Cache key for context
        """
        if context_version is not None:
            self.cache_set(key=context_key, value=context, version=context_version)
        self.logger.debug(
            "reschedule(%s, status=%s, ts=%s, delta=%s, duration=%s)",
            jid,
            status,
            ts,
            delta,
            duration,
        )
        self.pending.reschedule(jid, status=status, ts=ts, delta=delta, duration=duration)

    def apply_cache_ops(self) -> None:
        with self.cache_lock:
            cache_set_ops = self.cache_set_ops
            self.cache_set_ops = {}
        if not cache_set_ops:
            return
        cache = self.get_cache()
        for version in cache_set_ops:
            metrics[f"{self.name}_cache_set_requests"] += 1
            try:
                cache.set_many(cache_set_ops[version], version=version, ttl=self.CACHE_DEFAULT_TTL)
            except Exception as e:
                self.logger.error("Error writing cache: %s", e)
                metrics[f"{self.name}_cache_set_errors"] += 1

    def cache_set(self, key, value, version) -> None:
        with self.cache_lock:
            if version not in self.cache_set_ops:
                self.cache_set_ops[version] = {}
            self.cache_set_ops[version][key] = value

    def apply_metrics(self, d) -> None:
        """
        Append scheduler metrics to dictionary d
        Returns:
            Result of append scheduler metrics to dictionary d.
        """
        if self.executor:
            self.executor.apply_metrics(d)
        d.update({f"{self.name}_jobs_burst": len(self.jobs_burst)})

    def shutdown(self, sync: bool = False):
        self.to_shutdown = True
        if self.executor:
            f = self.executor.shutdown(sync)
        else:
            f = asyncio.Future()
            f.set_result(True)
        f.add_done_callback(lambda _: self.apply_ops())
        return f
