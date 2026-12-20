# ----------------------------------------------------------------------
# Syslog DataStream client
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.datastream.client import DataStreamClient


class SysologDataStreamClient(DataStreamClient):
    async def on_change(self, data) -> None:
        await self.service.update_source(data)

    async def on_delete(self, data) -> None:
        await self.service.delete_source(data["id"])

    async def on_ready(self) -> None:
        self.service.logger.info("Initial object mappings are ready")
