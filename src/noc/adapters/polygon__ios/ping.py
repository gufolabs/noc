# ---------------------------------------------------------------------
# Polygon.IOS.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import PolygonIOSProfile


class Script(BasePing[PolygonIOSProfile]):
    name = "Polygon.IOS.ping"

    rx_result = re.compile(
        r"Success rate is \d+ percent\((?P<success>\d+)\/(?P<count>\d+)\)"
        r"(,round-trip min\/avg\/max= (?P<min>\d+)\/(?P<avg>\d+)\/(?P<max>\d+) ms)?",
        re.MULTILINE,
    )

    def execute_cli(self, address=None, **kwargs: Any) -> Ping:
        cmd = f"ping {address}"
        pr = self.cli(cmd)
        match = self.ensure_search(self.rx_result, pr)
        min = match.group("min")
        avg = match.group("avg")
        max = match.group("max")
        r = {"success": match.group("success"), "count": match.group("count")}
        if min and avg and max:
            r["min"] = min
            r["avg"] = avg
            r["max"] = max
        return cast("Ping", r)
