# ---------------------------------------------------------------------
# Siklu.EH.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import SikluEHProfile


class Script(BasePing[SikluEHProfile]):
    name = "Siklu.EH.ping"
    # 5 packets transmitted, 5 received, 0% packet loss, time 3999ms
    # rtt min/avg/max/mdev = 0.058/0.063/0.083/0.013 ms
    rx_result = re.compile(
        r"^(?P<count>\d+)\s+packets transmitted,\s+"
        r"(?P<success>\d+)\s+received,.*?"
        r"rtt min/avg/max/mdev\s+=\s+(?P<min>\S+)/(?P<avg>\S+)/(?P<max>\S+)/",
        re.MULTILINE | re.DOTALL,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" -c {int(count)}"
        else:
            cmd += " -c 5"
        if size:
            cmd += f" -l {int(size)}"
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
