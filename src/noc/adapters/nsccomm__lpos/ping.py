# ---------------------------------------------------------------------
# NSCComm.LPOS.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import NSCCommLPOSProfile


class Script(BasePing[NSCCommLPOSProfile]):
    name = "NSCComm.LPOS.ping"

    rx_result = re.compile(
        r"^\s*Packets: Sent (?P<count>\d+), Received (?P<success>\d+), Lost.+\n"
        r"^Approximate round trip times:\s*\n"
        r"^\s*Minimum (?P<min>\S+)ms, Maximum (?P<max>\S+)ms, Average (?P<avg>\S+)ms",
        re.MULTILINE,
    )
    rx_result1 = re.compile(
        r"^\s*Packets: Sent (?P<count>\d+), Received (?P<success>\d+), Lost", re.MULTILINE
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, *args, **kwargs
    ) -> Ping:
        if not count:
            count = 3
        cmd = f"ping -t {int(count)} {address} "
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
        match = self.rx_result1.search(c)
        return {"success": int(match.group("success")), "count": int(match.group("count"))}
