# ---------------------------------------------------------------------
# f5.BIGIP.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import f5BIGIPProfile


class Script(BasePing[f5BIGIPProfile]):
    name = "f5.BIGIP.ping"

    rx_result = re.compile(
        r"(?P<count>\d+) packets transmitted, "
        r"(?P<success>\d+) received, \S+% packet loss, "
        r"time \d+ms\nrtt min/avg/max/mdev = (?P<min>\S+)/(?P<avg>\S+)/(?P<max>\S+)/\S+ ms",
        re.MULTILINE | re.DOTALL,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = ["run /util ping"]
        cmd.append(f"-c {int(count or 5)}")
        if size:
            cmd.append(f"-s {int(size)}")
        cmd.append(address)
        cmd = " ".join(cmd)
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
