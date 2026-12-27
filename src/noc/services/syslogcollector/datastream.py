# ----------------------------------------------------------------------
# Syslog DataStream client
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from typing import TYPE_CHECKING

# NOC modules
from noc.core.datastream.client import DataStreamClient

if TYPE_CHECKING:
    # NOC modules
    from noc.services.syslogcollector.service import SyslogCollectorService


class SysologDataStreamClient(DataStreamClient):
    service: SyslogCollectorService

    async def on_change(self, data) -> None:
        await self.service.update_source(data)

    async def on_delete(self, data) -> None:
        await self.service.delete_source(data["id"])

    async def on_ready(self) -> None:
        self.service.logger.info("Initial object mappings are ready")
