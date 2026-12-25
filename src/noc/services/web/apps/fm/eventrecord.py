# ---------------------------------------------------------------------
# FM event record (web)
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from dataclasses import dataclass

# Third-party modules
from jinja2 import Template as Jinja2Template

# NOC modules
from noc.models.eventclass import EventClass
from noc.models.managedobject import ManagedObject


@dataclass
class EventRecord:
    """
    In-memory view of a ClickHouse `events` row for the fm web apps.

    Timestamps are kept as raw ClickHouse strings (no parsing).
    """

    id: str
    timestamp: str
    managed_object: ManagedObject | None
    event_class: EventClass | None
    start_timestamp: str
    source: str
    raw_vars: dict
    resolved_vars: dict
    vars: dict
    status: str = "A"

    @classmethod
    def create_from_dict(cls, d: dict) -> EventRecord:
        """
        Create record from a ClickHouse `events` row
        """
        return cls(
            id=d["event_id"],
            timestamp=d["ts"],
            managed_object=(
                ManagedObject.get_by_bi_id(d["managed_object_bi_id"])
                if d.get("managed_object_bi_id")
                else None
            ),
            event_class=EventClass.get_by_bi_id(d["event_class_bi_id"]),
            start_timestamp=d["start_ts"],
            source=d["source"],
            raw_vars=d["raw_vars"],
            resolved_vars=d["resolved_vars"],
            vars=d["vars"],
        )

    def get_template_vars(self) -> dict:
        """
        Prepare template variables
        """
        v = dict(self.vars)
        v["event"] = self
        return v

    @property
    def subject(self) -> str:
        ec = self.event_class
        if ec is None or not ec.subject_template:
            return ""
        s = Jinja2Template(ec.subject_template).render(self.get_template_vars())
        if len(s) >= 255:
            s = s[:125] + " ... " + s[-125:]
        return s
