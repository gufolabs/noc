# ---------------------------------------------------------------------
# EdgeCore.ES.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import EdgeCoreESProfile


class Script(BasePing[EdgeCoreESProfile]):
    name = "EdgeCore.ES.ping"
    rx_rtt = re.compile(
        r"Minimum = (?P<min>\d+) ms, Maximum = (?P<max>\d+) ms, Average = (?P<avg>\d+) ms"
    )
    rx_count = re.compile(r"(?P<count>\d+) packets transmitted, (?P<success>\d+) packets received")

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, vrf=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" count {int(count)}"
        if size:
            cmd += f" size {int(size)}"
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
