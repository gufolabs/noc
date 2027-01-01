# ---------------------------------------------------------------------
# Iskratel.MBAN.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import IskratelMBANProfile


class Script(BasePing[IskratelMBANProfile]):
    name = "Iskratel.MBAN.ping"

    rx_result = re.compile(
        r"^(?P<count>\d+) packets transmitted, (?P<success>\d+) packets "
        r"received, \d+% packet loss\s*\nround-trip \(ms\)\s+min/avg/max = "
        r"(?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)",
        re.MULTILINE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, *args, **kwargs
    ) -> Ping:
        cmd = f"show ping {address}"
        if count is not None:
            cmd += f" number {count}"
        else:
            count = 3
        if size is not None:
            cmd += f" packetsize {size}"
        match = self.rx_result.search(self.cli(cmd))
        if match:
            return cast(
                "Ping",
                {
                    "success": match.group("success"),
                    "count": match.group("count"),
                    "min": match.group("min"),
                    "avg": match.group("avg"),
                    "max": match.group("max"),
                },
            )
        return {"success": 0, "count": count}
