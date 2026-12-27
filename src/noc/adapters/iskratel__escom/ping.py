# ---------------------------------------------------------------------
# Iskratel.ESCOM.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.ping import BasePing, Ping
from noc.core.validators import is_ipv4, is_ipv6

from .profile import IskratelESCOMProfile


class Script(BasePing[IskratelESCOMProfile]):
    name = "Iskratel.ESCOM.ping"
    rx_result1 = re.compile(
        r"(?P<count>\d+) packets transmitted, (?P<success>\d+) packets received, \d+% packet loss\n"
        r"round-trip \(ms\) min/avg/max = (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)",
        re.MULTILINE | re.DOTALL,
    )
    rx_result2 = re.compile(
        r"(?P<count>\d+) packets transmitted, (?P<success>\d+) packets received, \d+% packet loss"
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, vrf=None, **kwargs: Any
    ) -> Ping:
        if is_ipv4(address):
            cmd = f"ping ip {address}"
        elif is_ipv6(address):
            cmd = f"ping ipv6 {address}"
        if count:
            cmd += f" count {int(count)}"
        if size:
            cmd += f" size {int(size)}"
        s = self.cli(cmd)
        match = self.rx_result1.search(s)
        if match:
            return {
                "success": int(match.group("success")),
                "count": int(match.group("count")),
                "min": float(match.group("min")),
                "avg": float(match.group("avg")),
                "max": float(match.group("max")),
            }
        match = self.ensure_search(self.rx_result2, s)
        return {"success": int(match.group("success")), "count": int(match.group("count"))}
