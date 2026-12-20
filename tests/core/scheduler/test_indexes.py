# ----------------------------------------------------------------------
# Scheduler indexes test
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from collections.abc import Iterator

# Third-party modules
import pytest
from pymongo.errors import DuplicateKeyError

# NOC modules
from noc.core.scheduler.scheduler import CALLJOB_JCLS, Scheduler
from tests.database import DatabaseInfo


@pytest.fixture
def scheduler(database: DatabaseInfo) -> Iterator[Scheduler]:
    s = Scheduler("test_indexes")
    c = s.get_collection()
    yield s
    c.drop()


def index_names(c):
    return {i["name"] for i in c.list_indexes()}


def test_ensure_indexes_standalone(scheduler: Scheduler) -> None:
    s = scheduler
    s.ensure_indexes()
    c = s.get_collection()
    assert index_names(c) == {"_id_", "ts_1", "jcls_1_key_1", "key_1"}
    idx = next(i for i in c.list_indexes() if i["name"] == "jcls_1_key_1")
    assert idx["unique"]


def test_ensure_indexes_dropped_in_standalone(scheduler: Scheduler) -> None:
    s = scheduler
    c = s.get_collection()
    # Legacy indexes from another mode
    c.create_index([("ts", 1), ("shard", 1)], name="ts_1_shard_1")
    c.create_index([("shard", 1), ("ts", 1)], name="shard_1_ts_1")
    c.create_index([("jcls", 1)], name="jcls_1")
    s.ensure_indexes()
    assert index_names(c) == {"_id_", "ts_1", "jcls_1_key_1", "key_1"}


def test_ensure_indexes_distributed(scheduler: Scheduler) -> None:
    s = scheduler
    s.filter = {"shard": 0}
    s.ensure_indexes()
    c = s.get_collection()
    assert index_names(c) == {"_id_", "shard_1_ts_1", "jcls_1_key_1", "key_1"}


def test_ensure_indexes_dropped_in_distributed(scheduler: Scheduler) -> None:
    s = scheduler
    c = s.get_collection()
    # Legacy indexes from standalone mode
    c.create_index([("ts", 1)], name="ts_1")
    c.create_index([("ts", 1), ("shard", 1)], name="ts_1_shard_1")
    c.create_index([("jcls", 1)], name="jcls_1")
    s.filter = {"shard": 1}
    s.ensure_indexes()
    assert index_names(c) == {"_id_", "shard_1_ts_1", "jcls_1_key_1", "key_1"}


def test_unique_jcls_key(scheduler: Scheduler) -> None:
    s = scheduler
    s.ensure_indexes()
    c = s.get_collection()
    c.insert_one({"jcls": "x.Job", "key": "k1"})
    with pytest.raises(DuplicateKeyError):
        c.insert_one({"jcls": "x.Job", "key": "k1"})


def test_calljob_excluded_from_unique(scheduler: Scheduler) -> None:
    s = scheduler
    s.ensure_indexes()
    c = s.get_collection()
    c.insert_many(
        [
            {"jcls": CALLJOB_JCLS, "key": "h", "data": {"a": 1}},
            {"jcls": CALLJOB_JCLS, "key": "h", "data": {"a": 2}},
        ]
    )
    assert c.count_documents({}) == 2


def test_keyless_jobs_excluded_from_unique(scheduler: Scheduler) -> None:
    s = scheduler
    s.ensure_indexes()
    c = s.get_collection()
    # Missing key: corrupt docs are not indexed, uniqueness is not enforced
    c.insert_many(
        [
            {"jcls": "x.Job"},
            {"jcls": "x.Job"},
        ]
    )
    # Null key: indexed (one document per (jcls, key), upsert-protected),
    # so duplicates on the same jcls are rejected
    c.insert_one({"jcls": "x.Other", "key": None})
    with pytest.raises(DuplicateKeyError):
        c.insert_one({"jcls": "x.Other", "key": None})
    # Different jcls, same null key, is fine
    c.insert_one({"jcls": "x.Another", "key": None})
    assert c.count_documents({}) == 4
