# ---------------------------------------------------------------------
# MikroTik.RouterOS.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import MikroTikRouterOSProfile


class Script(BasePing[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.ping"

    rx_result = re.compile(
        r"^\s*sent=(?P<sent>\d+) received=(?P<received>\d+) "
        r"packet-loss=\d+% min-rtt=(?P<min>\d+)ms "
        r"avg-rtt=(?P<avg>\d+)ms max-rtt=(?P<max>\d+)ms",
        re.MULTILINE,
    )
    rx_result1 = re.compile(
        r"^\s*sent=(?P<sent>\d+) received=(?P<received>\d+) packet-loss=\d+%", re.MULTILINE
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"/ping {address}"
        if count:
            cmd += f" count={int(count)}"
        else:
            cmd += " count=5"
        if source_address:
            cmd += f" src-address={source_address}"
        if size:
            cmd += f" size={int(size)}"
        if df:
            cmd += " do-not-fragment"
        c = self.cli(cmd)
        match = self.rx_result.search(c)
        if match:
            return cast(
                "Ping",
                {
                    "success": match.group("received"),
                    "count": match.group("sent"),
                    "min": float(match.group("min")),
                    "avg": float(match.group("avg")),
                    "max": float(match.group("max")),
                },
            )
        match = self.ensure_search(self.rx_result1, c)
        return {"success": int(match.group("received")), "count": int(match.group("sent"))}
