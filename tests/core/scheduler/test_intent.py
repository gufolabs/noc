# ----------------------------------------------------------------------
#  Scheduler IntentStorage tests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import threading
from typing import Any, cast

# Third-party modules
from pymongo import DeleteOne, UpdateOne

# NOC modules
from noc.core.scheduler.intent import IntentStorage
from noc.core.scheduler.job import Job


def _by_jid(ops: list[UpdateOne | DeleteOne]) -> dict[str, UpdateOne | DeleteOne]:
    return {_filter(op)[Job.ATTR_ID]: op for op in ops}


def _update_op(ops: list[UpdateOne | DeleteOne], jid: str) -> UpdateOne:
    op = _by_jid(ops)[jid]
    assert isinstance(op, UpdateOne)
    return op


def _filter(op: UpdateOne | DeleteOne) -> dict[str, Any]:
    return cast("UpdateOne", op)._filter  # type: ignore[attr-defined]


def _set_op(op: UpdateOne) -> dict[str, Any]:
    return op._doc["$set"]  # type: ignore[attr-defined]


def _inc_op(op: UpdateOne) -> dict[str, Any]:
    return op._doc.get("$inc", {})  # type: ignore[attr-defined]


def test_reschedule_defaults() -> None:
    """Reschedule without options: waiting status, last and ts set, no increments."""
    storage = IntentStorage()
    before = dt.datetime.now()
    storage.reschedule("j1")
    after = dt.datetime.now()
    op = _update_op(storage.drain(), "j1")
    assert _filter(op) == {Job.ATTR_ID: "j1", Job.ATTR_STATUS: {"$ne": Job.S_SUSPEND}}
    set_op = _set_op(op)
    assert set_op[Job.ATTR_STATUS] == Job.S_WAIT
    assert Job.ATTR_LAST_STATUS not in set_op
    assert before <= set_op[Job.ATTR_LAST] <= after
    assert before <= set_op[Job.ATTR_TS] <= after
    assert Job.ATTR_LAST_DURATION not in set_op
    assert Job.ATTR_LAST_SUCCESS not in set_op
    assert _inc_op(op) == {}


def test_reschedule_with_ts() -> None:
    """Absolute ts is used as-is."""
    storage = IntentStorage()
    ts = dt.datetime(2026, 12, 31, 23, 59, 59)
    storage.reschedule("j1", ts=ts)
    assert _set_op(_update_op(storage.drain(), "j1"))[Job.ATTR_TS] == ts


def test_reschedule_with_delta() -> None:
    """Delta is converted to next run time."""
    storage = IntentStorage()
    before = dt.datetime.now()
    storage.reschedule("j1", delta=60)
    after = dt.datetime.now()
    ts = _set_op(_update_op(storage.drain(), "j1"))[Job.ATTR_TS]
    assert before + dt.timedelta(seconds=60) <= ts <= after + dt.timedelta(seconds=60)


def test_reschedule_with_duration() -> None:
    """Duration is recorded in last duration field."""
    storage = IntentStorage()
    storage.reschedule("j1", duration=1.5)
    assert _set_op(_update_op(storage.drain(), "j1"))[Job.ATTR_LAST_DURATION] == 1.5


def test_reschedule_success() -> None:
    """Success increments runs, sets last success and resets faults."""
    storage = IntentStorage()
    storage.reschedule("j1", status=Job.E_SUCCESS)
    op = _update_op(storage.drain(), "j1")
    set_op = _set_op(op)
    assert set_op[Job.ATTR_LAST_STATUS] == Job.E_SUCCESS
    assert set_op[Job.ATTR_LAST_SUCCESS] is not None
    assert set_op[Job.ATTR_FAULTS] == 0
    assert _inc_op(op) == {Job.ATTR_RUNS: 1}


def test_reschedule_exception() -> None:
    """Exception increments runs and faults, does not touch last success."""
    storage = IntentStorage()
    storage.reschedule("j1", status=Job.E_EXCEPTION)
    op = _update_op(storage.drain(), "j1")
    set_op = _set_op(op)
    assert set_op[Job.ATTR_LAST_STATUS] == Job.E_EXCEPTION
    assert Job.ATTR_LAST_SUCCESS not in set_op
    assert Job.ATTR_FAULTS not in set_op
    assert _inc_op(op) == {Job.ATTR_RUNS: 1, Job.ATTR_FAULTS: 1}


def test_reschedule_failed() -> None:
    """Plain failure increments runs only."""
    storage = IntentStorage()
    storage.reschedule("j1", status=Job.E_FAILED)
    op = _update_op(storage.drain(), "j1")
    set_op = _set_op(op)
    assert set_op[Job.ATTR_LAST_STATUS] == Job.E_FAILED
    assert Job.ATTR_LAST_SUCCESS not in set_op
    assert Job.ATTR_FAULTS not in set_op
    assert _inc_op(op) == {Job.ATTR_RUNS: 1}


def test_delete() -> None:
    """Delete renders DeleteOne by job id."""
    storage = IntentStorage()
    storage.delete("j1")
    op = _by_jid(storage.drain())["j1"]
    assert isinstance(op, DeleteOne)
    assert _filter(op) == {Job.ATTR_ID: "j1"}


def test_postpone() -> None:
    """Postpone renders waiting-to-postponed status update."""
    storage = IntentStorage()
    storage.postpone("j1")
    op = _update_op(storage.drain(), "j1")
    assert _filter(op) == {Job.ATTR_ID: "j1"}
    assert _set_op(op) == {Job.ATTR_STATUS: Job.S_POSTPONED}
    assert _inc_op(op) == {}


def test_last_wins_per_jid() -> None:
    """Only the last operation per job id is kept."""
    storage = IntentStorage()
    storage.reschedule("j1")
    storage.delete("j1")
    storage.postpone("j1")
    ops = storage.drain()
    assert len(ops) == 1
    op = _update_op(ops, "j1")
    assert _set_op(op) == {Job.ATTR_STATUS: Job.S_POSTPONED}


def test_last_wins_reschedule_coalesces_runs() -> None:
    """Two reschedules of the same job merge into a single run increment."""
    storage = IntentStorage()
    storage.reschedule("j1", status=Job.E_SUCCESS, delta=10)
    storage.reschedule("j1", status=Job.E_EXCEPTION, delta=20)
    op = _update_op(storage.drain(), "j1")
    assert _inc_op(op) == {Job.ATTR_RUNS: 1, Job.ATTR_FAULTS: 1}


def test_drain_returns_all_and_empties() -> None:
    """Drain removes all pending operations and is idempotent."""
    storage = IntentStorage()
    storage.reschedule("j1")
    storage.delete("j2")
    storage.postpone("j3")
    assert len(storage) == 3
    assert "j1" in storage
    ops = storage.drain()
    assert len(ops) == 3
    assert {_filter(op)[Job.ATTR_ID] for op in ops} == {"j1", "j2", "j3"}
    assert len(storage) == 0
    assert "j1" not in storage
    assert storage.drain() == []


def test_clear() -> None:
    """Clear drops all pending operations."""
    storage = IntentStorage()
    storage.reschedule("j1")
    storage.delete("j2")
    storage.clear()
    assert len(storage) == 0
    assert storage.drain() == []


def test_concurrent_ops_are_thread_safe() -> None:
    """Concurrent queuing and draining do not lose data or raise."""
    storage = IntentStorage()
    jids = [f"j{i}" for i in range(8)]

    def worker(n: int) -> None:
        for i in range(200):
            jid = jids[(n + i) % len(jids)]
            storage.reschedule(jid, delta=i % 3)
            if i % 50 == 0:
                storage.drain()

    threads = [threading.Thread(target=worker, args=(n,)) for n in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    # Every jid has at most one pending op; all are well-formed
    ops = storage.drain()
    by_jid = {_filter(op)[Job.ATTR_ID] for op in ops}
    assert len(by_jid) == len(ops)
    assert by_jid <= set(jids)
    for op in ops:
        assert isinstance(op, UpdateOne)
        assert Job.ATTR_TS in _set_op(op)
