# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import CiscoIOSProfile


class Script(BasePing[CiscoIOSProfile]):
    name = "Cisco.IOS.ping"
    rx_result = re.compile(
        r"^Success rate is \d+ percent \((?P<success>\d+)/(?P<count>\d+)\)"
        r"(, round-trip min/avg/max = (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)"
        r" ms)?",
        re.MULTILINE | re.DOTALL,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, vrf=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping ip {address}"
        if count:
            cmd += f" count {int(count)}"
        if source_address:
            cmd += f" source {source_address}"
        if size:
            cmd += f" size {int(size)}"
        if df:
            cmd += " df-bit"
        if vrf:
            cmd += f" vrf {vrf}"
        pr = self.cli(cmd)
        match = self.ensure_search(self.rx_result, pr)
        return cast(
            "Ping",
            {
                "success": match.group("success"),
                "count": match.group("count"),
                "min": match.group("min") or 0.0,
                "avg": match.group("avg") or 0.0,
                "max": match.group("max") or 0.0,
            },
        )
