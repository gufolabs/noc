#!./bin/python
# ---------------------------------------------------------------------
# Login service
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import asyncio
import datetime as dt
import heapq

# Third-party modules
import orjson

# NOC modules
from noc.config import config
from noc.core.msgstream.message import Message

# import time
from noc.core.service.base import BaseService
from noc.services.login.auth import get_exp_from_jwt


def parse_revoked_expired(value: str) -> dt.datetime:
    """
    Parse the ``expired`` field of a revokedtokens message.

    Accepts both the legacy naive format (UTC by construction, treated
    as such) and the UTC-offset format with a ``+00:00`` suffix.

    Args:
        value: ISO-8601 timestamp from the message payload.

    Returns:
        Timezone-aware UTC datetime.
    """
    try:
        return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%S%z")
    except ValueError:
        return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.UTC)


class LoginService(BaseService):
    name = "login"
    process_name = "noc-%(name).10s-%(instance).2s"
    use_mongo = True
    use_translation = True
    use_watchdog = config.watchdog.enable_watchdog

    OPENAPI_TAGS_DOCS = {
        "login": "Authentication services",
        "ext-ui": "Legacy ExtJS UI services. To be removed with decline of legacy UI",
    }

    def __init__(self) -> None:
        super().__init__()
        self.revoked_tokens = set()
        self.revoked_expiry = []
        self.revoked_cond = asyncio.Condition()

    async def revoke_token(self, token: str, audience: str) -> None:
        """
        Mark token as revoked. Any futher use will be prohibited
        Returns:
            str
        """
        ts = dt.datetime.now(dt.UTC)
        if token in self.revoked_tokens:
            return
        exp = dt.datetime.fromtimestamp(get_exp_from_jwt(token, audience), dt.UTC)
        msg = {
            "token": token,
            "ts": ts.isoformat(),
            "expired": exp.isoformat(),
        }
        self.publish(orjson.dumps(msg), "revokedtokens", 0)
        while token not in self.revoked_tokens:
            async with self.revoked_cond:
                await self.revoked_cond.wait()
        e2e = (dt.datetime.now(dt.UTC) - ts).total_seconds()
        timeout = min(max(e2e * 3, 1), 30)
        await asyncio.sleep(timeout)

    def is_revoked(self, token: str) -> bool:
        """
        Check if token is revoked
        Args:
            token: encoded JWT token to check
        Returns:
            True if token is revoked
        """
        return token in self.revoked_tokens

    async def on_revoked_token(self, msg: Message) -> None:
        msg_dict = orjson.loads(msg.value)
        self.revoked_tokens.add(msg_dict["token"])
        heapq.heappush(
            self.revoked_expiry,
            (
                parse_revoked_expired(msg_dict["expired"]),
                msg_dict["token"],
            ),
        )
        # Check expired tokens
        heapq.heapify(self.revoked_expiry)
        for r in self.revoked_expiry.copy():
            if r[0] >= dt.datetime.now(dt.UTC):
                break
            self.revoked_tokens.remove(r[1])
            heapq.heappop(self.revoked_expiry)

        async with self.revoked_cond:
            self.revoked_cond.notify_all()

    async def subscribe_streams(self) -> None:
        # revokedtokens is optional, so mark liftbridge as non-critical service.
        match config.msgstream.client_class:
            case "noc.core.msgstream.liftbridge.LiftBridgeClient":
                config.find_parameter("liftbridge.addresses").set_critical(False)
            case "noc.core.msgstream.kafka.KafkaClient":
                config.find_parameter("kafka.addresses").set_critical(False)
            case _:
                pass
        # expire = config.login.session_ttl
        # start_timestamp = time.time() - expire
        await self.subscribe_stream(
            "revokedtokens",
            0,
            self.on_revoked_token,
            # Disable on Liftbridge Bug for subscribe by timestamp
            # start_timestamp=start_timestamp,
            # start_position=StartPosition.TIMESTAMP,
            auto_set_cursor=False,
        )

    async def on_activate(self) -> None:
        self._require_loop().create_task(self.subscribe_streams())
