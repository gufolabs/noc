# ---------------------------------------------------------------------
# OS.Linux.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import OSLinuxProfile


class Script(BasePing[OSLinuxProfile]):
    name = "OS.Linux.ping"

    rx_result = re.compile(
        r"^(?P<count>\d+) packets transmitted, (?P<success>\d+) (packets received|received)"
        r", (?:\+\d+ errors, )?\d+% packet loss",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    rx_stat = re.compile(
        r"^\S+ min/avg/max(/mdev | )= (?P<min>\d+\.\d+)/(?P<avg>\d+\.\d+)/(?P<max>\d+\.\d+)",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = "ping -q"
        if count:
            cmd += f" -c {int(count)}"
        else:
            cmd += " -c 5"
        if source_address:
            cmd += f" -S {source_address}"
        if size:
            cmd += f" -s {int(size)}"
        if df:
            cmd += " -D"
        cmd += f" {address}"
        ping = self.cli(cmd)
        result = self.ensure_search(self.rx_result, ping)
        r = {"success": result.group("success"), "count": result.group("count")}
        stat = self.rx_stat.search(ping)
        if stat:
            r.update({"min": stat.group("min"), "avg": stat.group("avg"), "max": stat.group("max")})
        return cast("Ping", r)
