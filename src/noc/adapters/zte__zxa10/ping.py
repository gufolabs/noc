# ---------------------------------------------------------------------
# ZTE.ZXA10.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import ZTEZXA10Profile


class Script(BasePing[ZTEZXA10Profile]):
    name = "ZTE.ZXA10.ping"
    rx_fail = re.compile(r"Success rate is \d+ percent\((?P<success>\d+)/(?P<count>\d+)\)\.")
    rx_success = re.compile(
        r"Success rate is \d+ percent\((?P<success>\d+)/(?P<count>\d+)\),\s*"
        r"round-trip min/avg/max= (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+) ms\."
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, vrf=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" repaat {int(count)}"
        if size:
            cmd += f" size {int(size)}"
        if source_address:
            cmd += f" source {source_address}"
        v = self.cli(cmd)
        match = self.rx_success.search(v)
        if match:
            return {
                "success": int(match.group("success")),
                "count": int(match.group("count")),
                "min": float(match.group("min")),
                "avg": float(match.group("avg")),
                "max": float(match.group("max")),
            }
        match = self.ensure_search(self.rx_fail, v)
        return {"success": int(match.group("success")), "count": int(match.group("count"))}
