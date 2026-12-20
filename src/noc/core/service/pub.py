# ----------------------------------------------------------------------
# Liftbridge Publish API
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import logging

# NOC modules
from noc.core.ioloop.util import run_sync
from noc.core.msgstream.client import MessageStreamClient

logger = logging.getLogger(__name__)


def publish(
    value: bytes,
    stream: str,
    partition: int | None = None,
    key: bytes | None = None,
    headers: dict[str, bytes] | None = None,
) -> None:
    async def wrap() -> None:
        async with MessageStreamClient() as client:
            await client.publish(
                value=value, stream=stream, partition=partition, key=key, headers=headers
            )

    run_sync(wrap())
