# ---------------------------------------------------------------------
# Huawei.VRP.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import HuaweiVRPProfile


class Script(BasePing[HuaweiVRPProfile]):
    name = "Huawei.VRP.ping"
    rx_rtt = re.compile(r"round-trip min/avg/max = (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+) ms")
    rx_count = re.compile(
        r"(?P<count>\d+) packet\(s\) transmitted.+(?P<success>\d+) packet\(s\) received",
        re.MULTILINE | re.DOTALL,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, vrf=None, **kwargs: Any
    ) -> Ping:
        cmd = "ping -q"
        if count:
            cmd += f" -c {int(count)}"
        if size:
            cmd += f" -s {int(size)}"
        if source_address:
            cmd += f" -a {source_address}"
        cmd += f" {address}"
        pr = self.cli(cmd)
        m1 = self.ensure_search(self.rx_count, pr)
        m2 = self.ensure_search(self.rx_rtt, pr)
        return cast(
            "Ping",
            {
                "success": m1.group("success"),
                "count": m1.group("count"),
                "min": m2.group("min"),
                "avg": m2.group("avg"),
                "max": m2.group("max"),
            },
        )
