# ----------------------------------------------------------------------
# Test fm ClickHouse queries (post-ActiveEvent retirement)
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import re
from collections.abc import Iterator
from types import SimpleNamespace
from typing import Any

# Third-party modules
import pytest
from django.http import HttpRequest
from mongoengine import Q

# NOC modules
from noc.config import config
from noc.core.clickhouse.connect import ClickhouseClient, connection
from noc.core.clickhouse.error import ClickhouseError
from noc.models.eventclass import EventClass
from noc.models.mib import MIB

TABLES = ("events", "disposelog")


def _zero_literal(col_type: str) -> str:
    """Return a CH literal that is zero for the given column type."""
    base = col_type.removeprefix("LowCardinality(").removesuffix(")")
    if col_type == "Date":
        return "'1970-01-01'"
    if base.startswith("DateTime"):
        return "'1970-01-01 00:00:00'"
    if base == "String":
        return "''"
    if base == "IPv4":
        return "toIPv4('0.0.0.0')"
    if base.startswith("Array"):
        return "[]"
    if base.startswith("Map"):
        return "map()"
    if re.fullmatch(r"[UI]?Int\d*|Float\d*", base):
        return "0"
    msg = f"Unsupported ClickHouse type: {col_type}"
    raise ValueError(msg)


def _ts(value: dt.datetime) -> str:
    """Return a CH DateTime literal."""
    return f"'{value:%Y-%m-%d %H:%M:%S}'"


def _insert_rows(ch: ClickhouseClient, table: str, rows: list[dict[str, str]]) -> None:
    """
    Insert rows into a raw CH table (the plain name is a view over it).

    Columns are discovered from system.columns; a column not supplied in
    the row dict is filled with its type zero literal. Values are raw
    CH literals.
    """
    cols = ch.execute(
        "SELECT name, type FROM system.columns "
        "WHERE database = %s AND table = %s ORDER BY position",
        args=[config.clickhouse.db, table],
    )
    value_rows = []
    for row in rows:
        literals = [row.get(name) or _zero_literal(col_type) for name, col_type in cols]
        value_rows.append(f"({', '.join(literals)})")
    ch.execute(
        f"INSERT INTO {table} ({', '.join(name for name, _ in cols)}) VALUES {', '.join(value_rows)}"
    )


@pytest.fixture(scope="module")
def ch(database: Any) -> Iterator[ClickhouseClient]:
    """
    RW ClickHouse client with fresh events/disposelog tables.

    This module is the only ClickHouse writer in the test suite, so
    truncating the raw tables for the module scope is safe.
    """
    client = connection(read_only=False)
    for table in TABLES:
        client.execute(f"TRUNCATE TABLE raw_{table}")
    yield client
    for table in TABLES:
        client.execute(f"TRUNCATE TABLE raw_{table}")


def test_alarm_list_event_count(ch: ClickhouseClient) -> None:
    """
    Per-alarm event count for the alarm list. Mirrors the query in
    services/web/apps/fm/alarm/views.py::instance_to_dict.
    """
    now = dt.datetime.now().replace(microsecond=0)
    outside_window = now - dt.timedelta(days=31)
    _insert_rows(
        ch,
        "raw_disposelog",
        [
            # Inside the 30-day window
            {"ts": _ts(now), "event_id": "'ev-1'", "alarm_id": "'test-alarm-1'"},
            {"ts": _ts(now), "event_id": "'ev-2'", "alarm_id": "'test-alarm-1'"},
            # Duplicate event for the same alarm
            {"ts": _ts(now), "event_id": "'ev-1'", "alarm_id": "'test-alarm-1'"},
            # Outside the 30-day window
            {"ts": _ts(outside_window), "event_id": "'ev-3'", "alarm_id": "'test-alarm-1'"},
            # Another alarm
            {"ts": _ts(now), "event_id": "'ev-4'", "alarm_id": "'test-alarm-2'"},
        ],
    )
    n = ch.execute(
        """
        SELECT count(DISTINCT event_id)
        FROM disposelog
        WHERE alarm_id = %s
            AND ts >= toDateTime(now() - 30 * 86400)
        """,
        args=["test-alarm-1"],
    )[0][0]
    assert n == "2"


def test_report_classification_quality(ch: ClickhouseClient, database: Any, monkeypatch) -> None:
    """
    Classification quality report over the last 30 days of CH events.
    The report reads the RO client, which does not exist in the test
    ClickHouse, so the module-level connection is patched to the RW one.
    """
    # NOC modules
    import noc.services.web.apps.fm.reportclassificationquality as rcq

    unknown = EventClass.objects.get(name="Unknown | SNMP Trap")
    known = EventClass.objects.filter(~Q(name__startswith="Unknown | ")).first()
    assert known, "No non-unknown event class in test data"
    now = dt.datetime.now().replace(microsecond=0)
    outside_window = now - dt.timedelta(days=31)
    _insert_rows(
        ch,
        "raw_events",
        [
            # Unknown class — not classified
            {"ts": _ts(now), "event_class": str(unknown.bi_id)},
            {"ts": _ts(now), "event_class": str(unknown.bi_id)},
            # Known class — classified
            {"ts": _ts(now), "event_class": str(known.bi_id)},
            {"ts": _ts(now), "event_class": str(known.bi_id)},
            # Unresolved (0) — counted as classified by the report
            {"ts": _ts(now), "event_class": "0"},
            # Outside the 30-day window — not counted at all
            {"ts": _ts(outside_window), "event_class": str(unknown.bi_id)},
        ],
    )
    monkeypatch.setattr(rcq, "connection", lambda: ch)
    report = rcq.ReportClassificationQuality(site=SimpleNamespace(reports=[])).get_data(
        HttpRequest()
    )
    row = report.sections[1].data[0]
    assert row[0] == "Events (30 days)"
    assert row[1] == 3  # classified
    assert row[2] == 5  # total
    assert row[3] == 60.0  # quality %


def test_report_missed_mibs(ch: ClickhouseClient, database: Any, monkeypatch) -> None:
    """
    Missed MIBs report: trap OIDs without a registered MIB node.
    Same RO-to-RW connection patch as above.
    """
    # NOC modules
    import noc.services.web.apps.fm.reportmissedmibs as rmm

    # The report uses mapGet(), which the test ClickHouse may lack
    try:
        ch.execute("SELECT mapGet(map('a', 'b'), 'a')")
    except ClickhouseError:
        pytest.skip("ClickHouse lacks the mapGet function")
    trap_class = EventClass.objects.get(name="Unknown | SNMP Trap")
    # The MIBs are synced by the database fixture; sysDescr must resolve
    assert MIB.get_name("1.3.6.1.2.1.1") != "1.3.6.1.2.1.1"
    now = dt.datetime.now().replace(microsecond=0)
    outside_window = now - dt.timedelta(days=31)
    _insert_rows(
        ch,
        "raw_events",
        [
            # Registered MIB node — filtered out by the report
            {
                "ts": _ts(now),
                "event_class": str(trap_class.bi_id),
                "vars": "map('trap_oid', '1.3.6.1.2.1.1')",
            },
            {
                "ts": _ts(now),
                "event_class": str(trap_class.bi_id),
                "vars": "map('trap_oid', '1.3.6.1.2.1.1')",
            },
            # Unregistered OID — reported, count = 2
            {
                "ts": _ts(now),
                "event_class": str(trap_class.bi_id),
                "vars": "map('trap_oid', '9.9.9.9.9.1')",
            },
            {
                "ts": _ts(now),
                "event_class": str(trap_class.bi_id),
                "vars": "map('trap_oid', '9.9.9.9.9.1')",
            },
            # No trap_oid in vars — not counted
            {"ts": _ts(now), "event_class": str(trap_class.bi_id), "vars": "map('other', 'x')"},
            # Outside the 30-day window — not counted
            {
                "ts": _ts(outside_window),
                "event_class": str(trap_class.bi_id),
                "vars": "map('trap_oid', '9.9.9.9.9.1')",
            },
        ],
    )
    monkeypatch.setattr(rmm, "connection", lambda: ch)
    report = rmm.ReportMissedMIBs(site=SimpleNamespace(reports=[])).get_data()
    rows = report.sections[1].data
    assert len(rows) == 1
    assert rows[0][0] == "9.9.9.9.9.1"  # oid
    assert rows[0][1] == "9.9.9.9.9.1"  # MIB.get_name falls back to the raw OID
    assert rows[0][2] == 2  # count
