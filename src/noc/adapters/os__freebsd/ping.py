# ---------------------------------------------------------------------
# OS.FreeBSD.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import OSFreeBSDProfile


class Script(BasePing[OSFreeBSDProfile]):
    name = "OS.FreeBSD.ping"
    rx_result = re.compile(
        r"^\s*(?P<count>\d+) packets transmitted, (?P<success>\d+) packets "
        r"received, \d+\.\d+% packet loss\nround-trip min/avg/max/stddev = "
        r"(?P<min>\d+\.\d+)/(?P<avg>\d+\.\d+)/(?P<max>\d+\.\d+)/\d+\.\d+ ms",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    rx_result1 = re.compile(
        r"^\s*(?P<count>\d+) packets transmitted, (?P<success>\d+) packets "
        r"received, \d+\.\d+% packet loss\n",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = "ping -q"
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
        if match:
            return {
                "success": int(match.group("success")),
                "count": int(match.group("count")),
                "min": float(match.group("min")),
                "avg": float(match.group("avg")),
                "max": float(match.group("max")),
            }
        match = self.ensure_search(self.rx_result1, s)
        return {"success": int(match.group("success")), "count": int(match.group("count"))}
