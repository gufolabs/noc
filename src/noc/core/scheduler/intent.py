# ----------------------------------------------------------------------
# Scheduler Job Intents
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import threading

# Third-party modules
from pymongo import DeleteOne, UpdateOne

from .job import Job


class IntentStorage:
    """
    Thread-safe storage of pending job operations.

    Keeps a single operation per job id (last one wins) and renders it at
    queueing time, keeping the batching logic decoupled from the storage
    backend.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._ops: dict[str, UpdateOne | DeleteOne] = {}

    def reschedule(
        self,
        jid: str,
        status: str | None = None,
        ts: dt.datetime | None = None,
        delta: float | None = None,
        duration: float | None = None,
    ) -> None:
        """
        Queue a reschedule operation for the job.
        Args:
            jid: Job id
            status: Register run status
            ts: Set next run time (datetime)
            delta: Set next run time after delta seconds
            duration: Set last run duration (in seconds)
        """
        now = dt.datetime.now()
        set_op: dict[str, object] = {Job.ATTR_STATUS: Job.S_WAIT, Job.ATTR_LAST: now}
        inc_op: dict[str, int] = {}
        if status:
            set_op[Job.ATTR_LAST_STATUS] = status
        if ts:
            set_op[Job.ATTR_TS] = ts
        elif delta:
            set_op[Job.ATTR_TS] = now + dt.timedelta(seconds=delta)
        else:
            set_op[Job.ATTR_TS] = now
        if duration:
            set_op[Job.ATTR_LAST_DURATION] = duration
        if status:
            inc_op[Job.ATTR_RUNS] = 1
            if status == Job.E_SUCCESS:
                set_op[Job.ATTR_LAST_SUCCESS] = now
                set_op[Job.ATTR_FAULTS] = 0
            elif status == Job.E_EXCEPTION:
                inc_op[Job.ATTR_FAULTS] = 1
        op: dict[str, object] = {"$set": set_op}
        if inc_op:
            op["$inc"] = inc_op
        self._add(
            jid,
            UpdateOne({Job.ATTR_ID: jid, Job.ATTR_STATUS: {"$ne": Job.S_SUSPEND}}, op),
        )

    def delete(self, jid: str) -> None:
        """
        Queue a delete operation for the job.
        """
        self._add(jid, DeleteOne({Job.ATTR_ID: jid}))

    def postpone(self, jid: str) -> None:
        """
        Queue a postpone operation for the job.
        """
        self._add(jid, UpdateOne({Job.ATTR_ID: jid}, {"$set": {Job.ATTR_STATUS: Job.S_POSTPONED}}))

    def drain(self) -> list[UpdateOne | DeleteOne]:
        """
        Remove and return all pending operations.
        """
        with self._lock:
            ops = list(self._ops.values())
            self._ops.clear()
            return ops

    def clear(self) -> None:
        """
        Drop all pending operations.
        """
        with self._lock:
            self._ops.clear()

    def __contains__(self, jid: str) -> bool:
        with self._lock:
            return jid in self._ops

    def __len__(self) -> int:
        with self._lock:
            return len(self._ops)

    def _add(self, jid: str, op: UpdateOne | DeleteOne) -> None:
        with self._lock:
            self._ops[jid] = op
