# ----------------------------------------------------------------------
# Scheduler metrics test
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import asyncio
import datetime as dt
from collections.abc import Iterator
from typing import cast

# Third-party modules
import pytest

# NOC modules
from noc.core.perf import metrics
from noc.core.scheduler.error import RetryAfter
from noc.core.scheduler.job import Job
from noc.core.scheduler.scheduler import Scheduler
from noc.core.threadpool import ThreadPoolExecutor
from tests.database import DatabaseInfo

NAME = "test_metrics"


@pytest.fixture
def scheduler(database: DatabaseInfo) -> Iterator[Scheduler]:
    s = Scheduler(NAME)
    c = s.get_collection()
    yield s
    c.drop()


def test_run_status_metrics(scheduler: Scheduler):
    s = scheduler

    class TestJob(Job):
        name = "testjob"
        outcome = "success"

        def schedule_next(self, status):
            pass

        def can_run(self):
            return self.outcome != "deferred"

        def dereference(self):
            if self.outcome == "dereference":
                return 0
            return True

        def handler(self, **kwargs):
            if self.outcome == "failed":
                msg = "failed"
                raise Job.JobFailed(msg)
            if self.outcome == "exception":
                msg = "boom"
                raise ValueError(msg)
            if self.outcome == "retry":
                msg = "retry"
                raise RetryAfter(msg, 1)

    now = dt.datetime.now()
    for outcome in ["success", "failed", "exception", "deferred", "dereference", "retry"]:
        job = TestJob(s, {"_id": f"j-{outcome}", "key": "k", "jcls": "x.J", "ts": now})
        job.outcome = outcome
        job.run()
        # Counted for every job class, one-shot included
        assert metrics[f"{NAME}_jobs_{outcome}"].value == 1


def test_ticks_failed_on_run_pending_error(scheduler: Scheduler, monkeypatch) -> None:
    s = scheduler

    def boom():
        msg = "no mongo"
        raise RuntimeError(msg)

    monkeypatch.setattr(s, "run_pending", boom)
    assert s.scheduler_tick() == 0
    assert metrics[f"{NAME}_ticks_failed"].value == 1


def test_ticks_skipped_when_pool_saturated(scheduler: Scheduler):
    s = scheduler
    s.check_time = 10  # Shorten loop sleep
    s.to_shutdown = False

    class FakeExecutor:
        def may_submit(self):
            s.to_shutdown = True
            return False

    s.executor = cast("ThreadPoolExecutor", FakeExecutor())
    asyncio.run(s.scheduler_loop())
    assert metrics[f"{NAME}_ticks_skipped"].value == 1


def test_run_pending_lag_metrics(scheduler: Scheduler, monkeypatch):
    s = scheduler

    class FakeResult:
        def __init__(self, n):
            self.acknowledged = True
            self.modified_count = n

    class FakeCollection:
        def update_many(self, q, op):
            return FakeResult(len(q["_id"]["$in"]))

    class FakeExecutor:
        def __init__(self):
            self.submitted = []

        def may_submit(self):
            return True

        def get_free_workers(self):
            return 5

        def submit(self, func, **kwargs):
            self.submitted.append(func)

    now = dt.datetime.now()
    jobs = [
        Job(s, {"_id": "j1", "key": "k1", "ts": now - dt.timedelta(seconds=120), "jcls": "x.J"}),
        Job(s, {"_id": "j2", "key": "k2", "ts": now - dt.timedelta(seconds=2), "jcls": "x.J"}),
    ]
    s.jobs_burst = []
    monkeypatch.setattr(s, "get_collection", FakeCollection)
    executor = FakeExecutor()
    monkeypatch.setattr(s, "get_executor", lambda: executor)
    monkeypatch.setattr(s, "iter_pending_jobs", lambda limit: iter(jobs))
    assert s.run_pending() == 2
    assert len(executor.submitted) == 2
    assert metrics[f"{NAME}_jobs_lagged"].value == 2
    assert metrics[f"{NAME}_jobs_lag_seconds"].value == 122
