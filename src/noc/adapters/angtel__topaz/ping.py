# ---------------------------------------------------------------------
# Angtel.Topaz.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.ping import BasePing
from noc.core.validators import is_ipv4, is_ipv6

from .profile import AngtelTopazProfile


class Script(BasePing[AngtelTopazProfile]):
    name = "Angtel.Topaz.ping"
    rx_result1 = re.compile(
        r"(?P<count>\d+) packets transmitted, (?P<success>\d+) packets received, \d+% packet loss\n"
        r"round-trip \(ms\) min/avg/max = (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)",
        re.MULTILINE | re.DOTALL,
    )
    rx_result2 = re.compile(
        r"(?P<count>\d+) packets transmitted, (?P<success>\d+) packets received, \d+% packet loss"
    )

    def execute_cli(
        self,
        address=None,
        count=None,
        source_address=None,
        size=None,
        df=None,
        vrf=None,
        **kwargs: Any,
    ):
        if is_ipv4(address or ""):
            cmd = f"ping ip {address}"
        elif is_ipv6(address or ""):
            cmd = f"ping ipv6 {address}"
        if count:
            cmd += f" count {int(count)}"
        if size:
            cmd += f" size {int(size)}"
        s = self.cli(cmd)
        match = self.rx_result1.search(s)
        if match:
            return {
                "success": match.group("success"),
                "count": match.group("count"),
                "min": match.group("min"),
                "avg": match.group("avg"),
                "max": match.group("max"),
            }
        match = self.ensure_search(self.rx_result2, s)
        return {"success": match.group("success"), "count": match.group("count")}
