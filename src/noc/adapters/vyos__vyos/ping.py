# ---------------------------------------------------------------------
# VyOS.VyOS.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import VyOSVyOSProfile


class Script(BasePing[VyOSVyOSProfile]):
    name = "VyOS.VyOS.ping"

    rx_result = re.compile(
        r"^(?P<count>\d+) packets transmitted, (?P<success>\d+) received, "
        r"(?:\S+ errors, )?\d+(?:\.\d+)?% packet loss, time \d+ms\nrtt min/avg/max/mdev = "
        r"(?P<min>\d+\.\d+)/(?P<avg>\d+\.\d+)/(?P<max>\d+\.\d+)/\d+\.\d+ ms",
        re.MULTILINE,
    )
    rx_result1 = re.compile(
        r"^(?P<count>\d+) packets transmitted, (?P<success>0) received, \S+ errors, "
        r"100% packet loss, time \d+ms\n",
        re.MULTILINE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" count {count}"
        else:
            cmd += " count 5"
        if source_address:
            cmd += f" source-address {source_address}"
        if size:
            cmd += f" size {size}"
        if df:
            cmd += " do-not-fragment"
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
