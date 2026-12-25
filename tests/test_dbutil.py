# ----------------------------------------------------------------------
# dbutil tests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import math

# Third-party modules
import pytest

# NOC modules
# Project modules
from noc.core.dbutil import _quote, execute_values


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, "NULL"),
        (True, "TRUE"),
        (False, "FALSE"),
        (42, "42"),
        (-7, "-7"),
        (3.14, "3.14"),
        (-0.5, "-0.5"),
        ("abc", "'abc'"),
        ("O'Brien", "'O''Brien'"),
        ("back\\slash", "'back\\slash'"),
        ("", "''"),
        (b"\x01\x02", "'\\x0102'"),
        (dt.date(2026, 1, 2), "'2026-01-02'"),
        (dt.datetime(2026, 1, 2, 3, 4, 5), "'2026-01-02 03:04:05'"),
        (
            dt.datetime(2026, 1, 2, 3, 4, 5, 678901),
            "'2026-01-02 03:04:05.678901'",
        ),
        (
            dt.datetime(2026, 1, 2, 3, 4, 5, tzinfo=dt.UTC),
            "'2026-01-02 03:04:05'",
        ),
        (
            dt.datetime(2026, 1, 2, 3, 4, 5, tzinfo=dt.timezone(dt.timedelta(hours=5, minutes=30))),
            "'2026-01-02 03:04:05+05:30'",
        ),
        (
            dt.datetime(
                2026, 1, 2, 3, 4, 5, tzinfo=dt.timezone(dt.timedelta(hours=-5, minutes=-30))
            ),
            "'2026-01-02 03:04:05-05:30'",
        ),
        (
            dt.datetime(2026, 1, 2, 3, 4, 5, tzinfo=dt.timezone(dt.timedelta(hours=-5))),
            "'2026-01-02 03:04:05-05:00'",
        ),
        (
            dt.datetime(2026, 1, 2, 3, 4, 5, tzinfo=dt.timezone(dt.timedelta(hours=5, minutes=45))),
            "'2026-01-02 03:04:05+05:45'",
        ),
    ],
)
def test_quote(value, expected):
    assert _quote(value) == expected


@pytest.mark.parametrize("value", [math.inf, -math.inf, math.nan])
def test_quote_nonfinite_float(value):
    with pytest.raises(TypeError):
        _quote(value)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ([1, 2, 3], "{1,2,3}"),
        (["a", "b"], '{"a","b"}'),
        (['a"b', "c\\d"], '{"a\\"b","c\\\\d"}'),
        ([None], "{NULL}"),
        ([True, False], "{TRUE,FALSE}"),
        ([], "{}"),
    ],
)
def test_quote_array(value, expected):
    assert _quote(value) == expected


def test_quote_array_item_error():
    with pytest.raises(TypeError):
        _quote([object()])


def test_quote_error():
    with pytest.raises(TypeError):
        _quote({1: 2})


class _FakeCursor:
    def __init__(self):
        self.queries = []

    def execute(self, sql, params=None):
        self.queries.append(sql)


def test_execute_values_pages():
    cur = _FakeCursor()
    args = [(i, f"name{i}", None) for i in range(5)]
    execute_values(cur, "INSERT INTO t (a, b, c) VALUES %s", args, page_size=2)
    assert len(cur.queries) == 3
    assert cur.queries[0] == "INSERT INTO t (a, b, c) VALUES (0,'name0',NULL),(1,'name1',NULL)"
    assert cur.queries[1] == "INSERT INTO t (a, b, c) VALUES (2,'name2',NULL),(3,'name3',NULL)"
    assert cur.queries[2] == "INSERT INTO t (a, b, c) VALUES (4,'name4',NULL)"


def test_execute_values_default_page_size():
    cur = _FakeCursor()
    execute_values(cur, "INSERT INTO t VALUES %s", [(i,) for i in range(250)])
    assert len(cur.queries) == 3


def test_execute_values_empty():
    cur = _FakeCursor()
    execute_values(cur, "INSERT INTO t VALUES %s", [])
    assert cur.queries == []


@pytest.mark.parametrize("sql", ["INSERT INTO t VALUES", "INSERT INTO t VALUES %s, %s"])
def test_execute_values_sql_validation(sql):
    cur = _FakeCursor()
    with pytest.raises(ValueError):
        execute_values(cur, sql, [(1,)])
    assert cur.queries == []
