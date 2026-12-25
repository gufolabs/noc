# ----------------------------------------------------------------------
# Test Alarms Check (CPE alarm discovery)
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import time
from types import SimpleNamespace
from typing import Any

# Third-party modules
import orjson
from bson import ObjectId

# NOC modules
from noc.core.fm.enum import EventSource
from noc.core.fm.event import Event
from noc.services.discovery.jobs.periodic.alarms import AlarmsCheck


def _make_check(alarms: list[dict[str, Any]]) -> tuple[Any, list[bytes]]:
    """
    Build an AlarmsCheck without running a discovery job.

    Returns the check and the list capturing published payloads.
    """
    check: Any = object.__new__(AlarmsCheck)
    published: list[bytes] = []
    mo = SimpleNamespace(
        id=ObjectId(),
        name="device-1",
        address="10.0.0.1",
        pool=SimpleNamespace(name="default"),
        scripts=SimpleNamespace(get_alarms=lambda: alarms),
        events_stream_and_partition=("events.default", 0),
    )
    check.object = mo
    check.service = SimpleNamespace(
        publish=lambda payload, stream, partition: published.append(payload)
    )
    check.logger = SimpleNamespace(
        info=lambda *a, **k: None, warning=lambda *a, **k: None, debug=lambda *a, **k: None
    )
    return check, published


def _parse(payload: bytes) -> Event:
    """Parse a published payload the same way the classifier does."""
    return Event(**orjson.loads(payload))


def test_handler_publishes_classifiable_events(database: Any) -> None:
    """
    The handler publishes every device alarm as a classifier Event
    message; duplicates by device alarm id are collapsed (last wins).
    """
    alarms = [
        {
            "id": "A1",
            "ts": "2026-12-25T10:00:00",
            "path": ["no-such-cpe", "slot-7", "Port1"],
            "severity": "MAJOR",
        },
        # Duplicate id — the last one wins
        {
            "id": "A1",
            "ts": "2026-12-25T10:05:00",
            "path": ["no-such-cpe", "slot-7", "Port1"],
            "severity": "CRITICAL",
        },
        # Path without slot/interface
        {"id": "A2", "ts": "2026-12-25T11:00:00", "path": ["no-such-cpe-2"]},
        # No path at all
        {"id": "A3", "ts": "2026-12-25T12:00:00", "description": "no path alarm"},
    ]
    check, published = _make_check(alarms)
    check.handler()

    assert len(published) == 3

    # First event: CPE not resolved — falls back to the device
    e1 = _parse(published[0])
    assert e1.ts == int(time.mktime(dt.datetime(2026, 12, 25, 10, 5).timetuple()))
    assert e1.target.name == "device-1"
    assert e1.target.id == str(check.object.id)
    assert e1.target.pool == "default"
    assert e1.type.source == EventSource.OTHER
    vars1 = {d.name: d.value for d in e1.data}
    assert vars1["slot"] == "slot-7"
    assert vars1["interface"] == "Port1"
    assert vars1["severity"] == "CRITICAL"
    assert vars1["ts"] == "2026-12-25T10:05:00"

    # Second event: no slot/interface derived
    e2 = _parse(published[1])
    vars2 = {d.name: d.value for d in e2.data}
    assert "slot" not in vars2
    assert "interface" not in vars2

    # Third event: pathless alarm must not raise KeyError
    e3 = _parse(published[2])
    vars3 = {d.name: d.value for d in e3.data}
    assert vars3["description"] == "no path alarm"
    assert e3.target.id == str(check.object.id)
