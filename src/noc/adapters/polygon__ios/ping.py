# ---------------------------------------------------------------------
# Polygon.IOS.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.iping import BasePing, Ping

from .profile import PolygonIOSProfile


class Script(BasePing[PolygonIOSProfile]):
    name = "Polygon.IOS.ping"

    rx_result = re.compile(
        r"Success rate is \d+ percent\((?P<success>\d+)\/(?P<count>\d+)\)"
        r"(,round-trip min\/avg\/max= (?P<min>\d+)\/(?P<avg>\d+)\/(?P<max>\d+) ms)?",
        re.MULTILINE,
    )

    def execute_cli(self, address) -> Ping:
        cmd = f"ping {address}"
        pr = self.cli(cmd)
        match = self.rx_result.search(pr)
        min = match.group("min")
        avg = match.group("avg")
        max = match.group("max")
        r = {"success": match.group("success"), "count": match.group("count")}
        if min and avg and max:
            r["min"] = min
            r["avg"] = avg
            r["max"] = max
        return r
