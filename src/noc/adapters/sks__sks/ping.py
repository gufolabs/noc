# ---------------------------------------------------------------------
# SKS.SKS.ping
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

from .profile import SKSSKSProfile


class Script(BasePing[SKSSKSProfile]):
    name = "SKS.SKS.ping"
    rx_result1 = re.compile(
        r"(?P<count>\d+) packets transmitted, "
        r"(?P<success>\d+) packets received, \d+% packet loss\n"
        r"round-trip( \(ms\))? min/avg/max = "
        r"(?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)",
        re.MULTILINE,
    )
    rx_result2 = re.compile(
        r"(?P<count>\d+) packets transmitted, "
        r"(?P<success>\d+) packets received, \d+% packet loss"
    )

    def execute_cli(
        self, address=None, count=None, source_address=None, size=None, **kwargs: Any
    ) -> Ping:
        if is_ipv4(address or ""):
            cmd = f"ping ip {address}"
        elif is_ipv6(address or ""):
            cmd = f"ping ipv6 {address}"
        if count:
            cmd += f" count {int(count)}"
        if size:
            cmd += f" size {int(size)}"
        try:
            s = self.cli(cmd)
        except self.CLISyntaxError:
            if is_ipv4(address or ""):
                cmd = "ping"
            elif is_ipv6(address or ""):
                cmd = "ping6 %s"
            if count:
                cmd += f" -n {int(count)}"
            if size:
                cmd += f" -l {int(size)}"
            cmd = f"{cmd} {address}"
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
