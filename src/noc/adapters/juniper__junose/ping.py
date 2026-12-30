# ---------------------------------------------------------------------
# Juniper.JUNOSe.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping
from noc.core.validators import is_ipv4

from .profile import JuniperJUNOSeProfile


class Script(BasePing[JuniperJUNOSeProfile]):
    name = "Juniper.JUNOSe.ping"
    rx_result = re.compile(
        r"Success rate = \d+% \((?P<success>\d+)/(?P<count>\d+)\), "
        r"round-trip min/avg/max = (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+) ms"
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, vrf=None, **kwargs: Any
    ) -> Ping:
        cmd = "ping"
        if is_ipv4(address):
            cmd += " ip"
        else:
            cmd += " ipv6"
        if vrf:
            cmd += f" vrf {vrf}"
        cmd += f" {address}"
        if count:
            cmd += f" {int(count)}"
        if source_address:
            cmd += f" source address {source_address}"
        if size:
            cmd += f" data-size {int(size)}"
        s = self.cli(cmd)
        match = self.rx_result.search(s)
        if match:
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
        match = self.rx_result1.search(s)
        return {"success": match.group("success"), "count": match.group("count")}
