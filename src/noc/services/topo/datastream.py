# ----------------------------------------------------------------------
# Topo DataStream client
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from typing import TYPE_CHECKING, Any

# NOC modules
from noc.core.datastream.client import DataStreamClient

if TYPE_CHECKING:
    # NOC modules
    from noc.services.topo.service import TopoService

from .types import ObjectSnapshot


class TopoDataStreamClient(DataStreamClient):
    service: TopoService

    async def on_change(self, data: dict[str, Any]) -> None:
        links: list[int] = []
        uplinks: list[int] = []
        for iface in data.get("interfaces", []):
            for link in iface.get("link", []):
                links.append(int(link["object"]))
                if link.get("is_uplink"):
                    uplinks.append(int(link["object"]))
        snapshot = ObjectSnapshot(
            id=int(data["id"]),
            level=data["object_profile"]["level"],
            links=links or None,
            uplinks=uplinks or None,
        )
        await self.service.on_change(snapshot)

    async def on_delete(self, data) -> None:
        await self.service.on_delete(int(data["id"]))

    async def on_ready(self) -> None:
        await self.service.set_ready()
