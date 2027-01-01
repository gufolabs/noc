# ---------------------------------------------------------------------
# 3Com.4500.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import _3Com4500Profile


class Script(BasePing[_3Com4500Profile]):
    name = "3Com.4500.ping"

    rx_result = re.compile(
        r"\s+(?P<count>\d+) packet\(s\) transmitted.\s+(?P<success>\d+) "
        r"packet\(s\) received.\s+\S+% packet loss.\s+"
        r"round-trip min/avg/max = (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+) ms",
        re.DOTALL | re.MULTILINE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = "ping -q"
        if df:
            cmd += " -f"
        if count:
            cmd += f" -c {int(count)}"
        if size:
            cmd += f" -s {int(size)}"
        if source_address:
            cmd += f" -a {source_address}"
        cmd += f" {address}"
        ping = self.cli(cmd)
        result = self.ensure_search(self.rx_result, ping)
        return cast(
            "Ping",
            {
                "success": result.group("success"),
                "count": result.group("count"),
                "min": result.group("min"),
                "avg": result.group("avg"),
                "max": result.group("max"),
            },
        )
