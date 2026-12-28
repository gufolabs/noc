# ---------------------------------------------------------------------
# GWD.GFA.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import GWDGFAProfile


class Script(BasePing[GWDGFAProfile]):
    name = "GWD.GFA.ping"

    rx_result = re.compile(
        r"^\s*(?P<count>\d+) packets transmitted, (?P<success>\d+) packets "
        r"received, \d+% packet loss\n\nround-trip\(ms\) min/avg/max = "
        r"(?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )

    rx_result1 = re.compile(
        r"^\s*(?P<count>\d+) packets transmitted, (?P<success>\d+) packets "
        r"received, \d+% packet loss\n",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )

    def execute_cli(
        self, address=None, count=None, source_address=None, size=None, df=None, *args, **kwargs
    ) -> Ping:
        cmd = "ping"
        if count is not None:
            cmd += f" -n {int(count)}"
        if source_address is not None:
            cmd += f" -source {source_address}"
        if size is not None:
            cmd += f" -l {int(size)}"
        cmd += f" {address}"
        c = self.cli(cmd)
        match = self.rx_result.search(c)
        if match:
            return {
                "success": int(match.group("success")),
                "count": int(match.group("count")),
                "min": float(match.group("min")),
                "avg": float(match.group("avg")),
                "max": float(match.group("max")),
            }
        match = self.ensure_search(self.rx_result1, c)
        return {"success": int(match.group("success")), "count": int(match.group("count"))}
