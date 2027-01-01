# ----------------------------------------------------------------------
# Alcatel.AOS.ping
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import AlcatelAOSProfile


class Script(BasePing[AlcatelAOSProfile]):
    name = "Alcatel.AOS.ping"
    rx_result = re.compile(
        r"^(?P<success>\d+)\s+packets transmitted,\s+(?P<count>\d+)\s+"
        r"packets received,\s+\d+%\s+packet loss?\nround-trip \(ms\)\s+"
        r"min/avg/max\s+=\s+(?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)?",
        re.MULTILINE | re.DOTALL,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" count {int(count)}"
        else:
            cmd += " count 5"
        if source_address:
            cmd += f" source {source_address}"
        if size:
            cmd += f" size {int(size)}"
        if df:
            cmd += " df-bit"
        pr = self.cli(cmd)
        match = self.rx_result.search(pr)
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
        return {"success": 0, "count": count or 5}
