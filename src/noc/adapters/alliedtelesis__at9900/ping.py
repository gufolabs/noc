# ---------------------------------------------------------------------
# AlliedTelesis.AT9900.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import AlliedTelesisAT9900Profile


class Script(BasePing[AlliedTelesisAT9900Profile]):
    name = "AlliedTelesis.AT9900.ping"
    rx_result = re.compile(
        r"Echo reply (?P<count>\d+) from [\d\.]+ time delay (?P<resp>\d+.\d+) ms",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, address, size=None, count=None, timeout=None, **kwargs: Any) -> Ping:
        cmd = f"ping {address}"
        pr = self.cli(cmd).replace("\n\n", "\n")
        r = []
        n = 0
        avg1 = 0
        for l in pr.split("\n"):
            match = self.rx_result.match(l.strip())
            if match:
                r.append(match.group("resp"))
                n += float(match.group("resp"))
                count = match.group("count")
        avg1 = round(float(n / len(r)), 3)
        return cast(
            "Ping", {"success": len(r), "count": count, "min": min(r), "avg": avg1, "max": max(r)}
        )
