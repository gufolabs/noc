# ---------------------------------------------------------------------
# Qtech.QSW.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import QtechQSWProfile


class Script(BasePing[QtechQSWProfile]):
    name = "Qtech.QSW.ping"

    rx_result = re.compile(
        r"^(?P<count>\d+) packets transmitted, (?P<success>\d+) (packets received|received), \d+% packet loss$",
        re.MULTILINE,
    )
    rx_stat = re.compile(
        r"^round-trip \(ms\)\s+min/avg/max = (?P<min>.+)/(?P<avg>.+)/(?P<max>.+)$", re.MULTILINE
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = "ping"
        if count:
            cmd += f" -c {int(count)}"
        if size:
            cmd += f" -s {int(size)}"

        """
        # Don't implemented, may be in future firmware revisions ?
        if source_address:
            cmd+=" source %s" % source_address
        if df:
            cmd+=" df-bit"
        """

        cmd += f" {address}"
        ping = self.cli(cmd)
        result = self.ensure_search(self.rx_result, ping)
        r = {"success": result.group("success"), "count": result.group("count")}
        stat = self.rx_stat.search(ping)
        if stat:
            r.update({"min": stat.group("min"), "avg": stat.group("avg"), "max": stat.group("max")})
        return cast("Ping", r)
