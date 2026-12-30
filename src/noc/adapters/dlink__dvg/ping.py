# ---------------------------------------------------------------------
# DLink.DVG.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import DLinkDVGProfile


class Script(BasePing[DLinkDVGProfile]):
    name = "DLink.DVG.ping"

    rx_result = re.compile(
        r"^(?P<count>\d+) packets transmitted, (?P<success>\d+) "
        r"(packets received|received), \d+% packet loss$",
        re.MULTILINE,
    )
    rx_stat = re.compile(
        r"^round-trip min/avg/max = (?P<min>.+)/(?P<avg>.+)/(?P<max>.+) ms$", re.MULTILINE
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" {int(count)}"
        else:
            cmd += " 5"
        if size:
            cmd += f" {int(size)}"
        else:
            cmd += " 64"
        ping = self.cli(cmd)
        result = self.rx_result.search(ping)
        if result:
            r = {"success": result.group("success"), "count": result.group("count")}
        else:
            raise self.NotSupportedError
        stat = self.rx_stat.search(ping)
        if stat:
            r.update({"min": stat.group("min"), "avg": stat.group("avg"), "max": stat.group("max")})
        return cast("Ping", r)
