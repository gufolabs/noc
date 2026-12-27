# ---------------------------------------------------------------------
# Huawei.VRP3.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import HuaweiVRP3Profile


class Script(BasePing[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.ping"

    rx_result1 = re.compile(
        r"^\s*Ping statistics for \S+:\s*\n"
        r"^\s*Sent packets\s+: (?P<count>\d+)\s*\n"
        r"^\s*Received packets\s+: (?P<success>\d+)\s*\n"
        r"^\s*.+\n"
        r"^\s*Minimum = (?P<min>\d+)ms, Maximum = (?P<max>\d+)ms, Average = (?P<avg>\d+)ms\s*\n",
        re.MULTILINE | re.DOTALL,
    )
    rx_result2 = re.compile(
        r"^\s*Ping statistics for \S+:\s*\n"
        r"^\s*Sent packets\s+: (?P<count>\d+)\s*\n"
        r"^\s*Received packets\s+: (?P<success>\d+)\s*\n",
        re.MULTILINE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" -c {int(count)}"
        else:
            cmd += " -c 3"
            count = 3
        if size:
            cmd += f" -s {int(size)}"
        else:
            cmd += " -s 56"
        cmd += " -t 1000"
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
