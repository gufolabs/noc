# ---------------------------------------------------------------------
# Qtech.QSW.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import QtechQSW2800Profile


class Script(BasePing[QtechQSW2800Profile]):
    name = "Qtech.QSW2800.ping"

    rx_stat = re.compile(
        r"Success rate is \d+ percent \((?P<success>\d+)/(?P<count>\d+)\), round-trip min/avg/max = (?P<min>.+)/(?P<avg>.+)/(?P<max>.+) ms",
        re.MULTILINE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = "ping"
        cmd += f" {address}"
        ping = self.cli(cmd)
        result = self.ensure_search(self.rx_stat, ping)
        return cast(
            "Ping",
            {
                "success": result.group("success"),
                "count": result.group("count"),
                "min": result.group("min"),
                "avg": result.group("avg"),
                "max": result.group("max"),
            },
        )
