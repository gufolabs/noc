# ---------------------------------------------------------------------
# Orion.NOS.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import OrionNOSProfile


class Script(BasePing[OrionNOSProfile]):
    name = "Orion.NOS.ping"
    rx_result = re.compile(
        r"^(?P<count>\d+) packets transmitted,\s*\n"
        r"^(?P<success>\d+) packets received, Success rate is .+\n"
        r"^round-trip \(ms\)  min/avg/max = "
        r"(?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)",
        re.MULTILINE,
    )

    def execute_cli(
        self,
        address=None,
        count=None,
        source_address=None,
        size=None,
        df=None,
        vrf=None,
        **kwargs: Any,
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" count {int(count)}"
        else:
            count = 5
        if size:
            cmd += f" size {int(size)}"
        s = self.cli(cmd)
        match = self.rx_result.search(s)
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
