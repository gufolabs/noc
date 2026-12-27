# ----------------------------------------------------------------------
# ResourceItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from pydantic import BaseModel

from .capsitem import CapsItem
from .dataitem import DataItem


class ResourceItem(BaseModel):
    """
    Attributes:
        data: Setting data
        labels: List of resource labels
        service_groups: List or Resource groups
        user: User setting data (for manual)
    """

    data: list[DataItem]
    id: str | None = None
    labels: list[str] | None = None
    service_groups: list[str] | None = None
    # Remote System map
    mappings: dict[str, str] | None = None
    # Caps
    caps: list[CapsItem] | None = None
    user: Any | None = None  # User for changes
    # Send workflow event
    event: str | None = None

    def merge_data(self, ri: ResourceItem, systems_priority: list[str] | None = None) -> None:
        """Merge data over Multiple Resource Item"""
        if not self.mappings:
            self.mappings = {}
        for m in ri.mappings or {}:
            if m not in self.mappings:
                self.mappings[m] = ri.mappings[m]
        # keys = {(d.name, d.remote_system) for d in self.data}
        data = {d.name: d for d in self.data}
        for d in ri.data:
            if d.name not in data or (not data[d.name].remote_system and d.remote_system):
                # Remote System priority over discovered data
                data[d.name] = d
                continue
            if (
                not systems_priority
                or not d.remote_system
                or d.remote_system not in systems_priority
            ):
                continue
            if data[d.name].remote_system not in systems_priority:
                data[d.name] = d
                continue
            i1, i2 = (
                systems_priority.index(d.remote_system),
                systems_priority.index(data[d.name].remote_system),
            )
            if i1 > i2:
                data[d.name] = d
        self.data = list(data.values())
        if not self.caps:
            self.caps = []
        if ri.caps:
            self.merge_caps(ri.caps)

    def has_rs_data(self) -> bool:
        """Check remote system data"""
        return any(d.remote_system for d in self.data)

    def merge_caps(self, caps: list[CapsItem]) -> None:
        """Merge Capabilities"""
        if not self.caps:
            self.caps = []
        rs_ids = {c.remote_system for c in self.caps if c.remote_system}
        for c in caps:
            if c.remote_system in c.remote_system in rs_ids:
                continue
            self.caps.append(c)
