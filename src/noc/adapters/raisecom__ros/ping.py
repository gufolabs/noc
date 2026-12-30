# ---------------------------------------------------------------------
# Raisecom.ROS.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import RaisecomROSProfile


class Script(BasePing[RaisecomROSProfile]):
    name = "Raisecom.ROS.ping"
    rx_result = re.compile(
        r"^(?P<success>\d+)\s+packets transmitted,\s+"
        r"(?P<count>\d+)\s+packets received,.+"
        r"min/avg/max\s+=\s+(?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)?",
        re.MULTILINE | re.DOTALL,
    )

    def execute_cli(
        self, address=None, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if self.is_iscom2624g:
            if count:
                cmd += f" c {int(count)}"
            else:
                cmd += " c 5"
            if size:
                cmd += f" s {int(size)}"
        else:
            if count:
                cmd += f" count {int(count)}"
            else:
                cmd += " count 5"
            if size:
                cmd += f" size {int(size)}"
        pr = self.cli(cmd)
        if " is alive" in pr:
            return {"success": 1, "count": 1, "min": 0, "avg": 0, "max": 0}
        if "no answer from" in pr:
            return {"success": 0, "count": 1}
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
