# ---------------------------------------------------------------------
# Huawei.MA5600T.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import HuaweiMA5600TProfile


class Script(BasePing[HuaweiMA5600TProfile]):
    name = "Huawei.MA5600T.ping"

    rx_result1 = re.compile(
        r"^\s*(?P<count>\d+) packets transmitted\s*\n"
        r"^\s*(?P<success>\d+) packets received\s*\n"
        r"^\s*.+\n"
        r"^\s*round-trip min/avg/max = (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+) ms\s*\n",
        re.MULTILINE | re.DOTALL,
    )

    rx_result2 = re.compile(
        r"^\s*(?P<count>\d+) packets transmitted\s*\n"
        r"^\s*(?P<success>\d+) packets received\s*\n",
        re.MULTILINE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = "ping"
        if count:
            cmd += f" -c {int(count)}"
        else:
            cmd += " -c 5"
            count = 5
        if size:
            cmd += f" -s {int(size)}"
        cmd += f" {address}"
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
