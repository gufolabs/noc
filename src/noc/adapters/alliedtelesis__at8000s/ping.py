# ---------------------------------------------------------------------
# AlliedTelesis.AT8000S.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# coded by azhur
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import AlliedTelesisAT8000SProfile


class Script(BasePing[AlliedTelesisAT8000SProfile]):
    name = "AlliedTelesis.AT8000S.ping"

    rx_result = re.compile(
        r"^(?P<count>\d+) packets transmitted, (?P<success>\d+) packets "
        r"received, \d+% packet loss\n",
        re.MULTILINE,
    )
    rx_result1 = re.compile(
        r"^round-trip \(ms\) min/avg/max = (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)?", re.MULTILINE
    )

    def execute(self, address, size=None, count=None, timeout=None, **kwargs: Any) -> Ping:
        cmd = f"ping {address}"
        if size:
            cmd += f" size {int(size)}"
        if count:
            cmd += f" count {int(count)}"
        if timeout:
            cmd += f" timeout {int(timeout)}"
        pr = self.cli(cmd)
        pr = self.strip_first_lines(pr, 1)
        match = self.ensure_search(self.rx_result, pr)
        r = {"success": match.group("success"), "count": match.group("count")}
        match = self.rx_result1.search(pr)
        if match:
            r.update(
                {"min": match.group("min"), "avg": match.group("avg"), "max": match.group("max")}
            )
        return cast("Ping", r)
