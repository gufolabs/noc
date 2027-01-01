# ---------------------------------------------------------------------
# AlliedTelesis.AT9400.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import AlliedTelesisAT9400Profile


class Script(BasePing[AlliedTelesisAT9400Profile]):
    name = "AlliedTelesis.AT9400.ping"
    rx_result = re.compile(r"^Reply from [\d\.]+ time=(?P<resp>\d+)ms$", re.MULTILINE | re.DOTALL)

    def execute(self, address, size=None, count=None, timeout=None, **kwargs: Any) -> Ping:
        cmd = f"ping {address}"
        pr = self.cli(cmd)
        r = []
        n = 0
        for l in pr.split("\n"):
            match = self.rx_result.match(l.strip())
            if match:
                r.append(match.group("resp"))
                n += int(match.group("resp"))
        avg1 = int(n / len(r))
        return cast(
            "Ping", {"success": len(r), "count": 4, "min": min(r), "avg": avg1, "max": max(r)}
        )
