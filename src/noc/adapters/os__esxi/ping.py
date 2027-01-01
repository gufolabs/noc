# ---------------------------------------------------------------------
# OS.ESXi.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import OSESXiProfile


class Script(BasePing[OSESXiProfile]):
    name = "OS.ESXi.ping"
    rx_result = re.compile(
        r"^\s*(?P<count>\d+) packets transmitted, "
        r"(?P<success>\d+) packets received, \d+% packet loss\n"
        r"round-trip min/avg/max = (?P<min>\d+\.\d+)/(?P<avg>\d+\.\d+)/"
        r"(?P<max>\d+\.\d+) ms",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = "ping"
        if count:
            cmd += f" -c {int(count)}"
        else:
            cmd += " -c 5"
        if source_address:
            cmd += f" -S {source_address}"
        if size:
            cmd += f" -s {int(size)}"
        if df:
            cmd += " -D"
        cmd += f" {address}"
        s = self.cli(cmd)
        match = self.rx_result.search(s)
        if not match:
            msg = "Unknown ping utiliy"
            raise self.UnexpectedResultError(msg)
        return cast(
            "Ping",
            {
                "success": match.group("success"),
                "count": match.group("count"),
                "min": match.group("min"),
                "avg": match.group("avg"),
                "max": match.group("max"),
            },
        )
