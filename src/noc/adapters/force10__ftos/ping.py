# ---------------------------------------------------------------------
# Force10.FTOS.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import Force10FTOSProfile


class Script(BasePing[Force10FTOSProfile]):
    name = "Force10.FTOS.ping"
    rx_result = re.compile(
        r"^Success rate is \d+(?:\.\d+) percent \((?P<success>\d+)/(?P<count>\d+)\)(, round-trip min/avg/max = (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+) \(ms\))?",
        re.MULTILINE | re.DOTALL,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        pr = self.cli(cmd)
        match = self.ensure_search(self.rx_result, pr)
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
