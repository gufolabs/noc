# ----------------------------------------------------------------------
# Metricscollector DataStream client
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.datastream.client import DataStreamClient


class MetricsDataStreamClient(DataStreamClient):
    async def on_change(self, data) -> None:
        assert self.service is not None
        await self.service.update_metric_type(data)

    async def on_delete(self, data) -> None:
        assert self.service is not None
        await self.service.delete_metric_type(data["id"])

    async def on_ready(self) -> None:
        assert self.service is not None
        await self.service.on_ready()


class SourceStreamClient(DataStreamClient):
    async def on_change(self, data) -> None:
        assert self.service is not None
        await self.service.update_source(data)

    async def on_delete(self, data) -> None:
        assert self.service is not None
        await self.service.delete_source(data["id"])

    async def on_ready(self) -> None:
        assert self.service is not None
        await self.service.on_event_source_ready()
        self.service.logger.info("Initial object mappings are ready")
