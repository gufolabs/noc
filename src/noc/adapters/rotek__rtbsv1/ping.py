# ---------------------------------------------------------------------
# Rotek.RTBSv1.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import RotekRTBSv1Profile


class Script(BasePing[RotekRTBSv1Profile]):
    name = "Rotek.RTBSv1.ping"

    rx_result = re.compile(
        r"^(?P<count>\d+) packets transmitted, (?P<success>\d+) (packets received|received),(?:\s|\s\S+ errors, )\d+% packet loss.",
        re.MULTILINE,
    )
    rx_stat = re.compile(
        r"^rtt min/avg/max/mdev = (?P<min>.+)/(?P<avg>.+)/(?P<max>.+)/(?P<mdev>.+)\s.", re.MULTILINE
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        try:
            # Linux mode
            cmd = "ping "
            if count:
                cmd += f"-c {int(count)} "
            if size:
                cmd += f"-s {int(size)} "
            cmd += address
            ping = self.cli(cmd)
        except self.CLISyntaxError:
            cmd = f"ping {address}"
            ping = self.cli(cmd)
        # Not works
        # if count:
        #     cmd += " count %d" % int(count)
        # if size:
        #     cmd += " size %d" % int(size)
        # Don't implemented, may be in future firmware revisions ?
        # if source_address:
        #    cmd+=" source %s" % source_address
        # if df:
        #    cmd+=" df-bit"
        if "Network is unreachable" in ping:
            return {"success": 0, "count": count or 5}
        result = self.ensure_search(self.rx_result, ping)
        r = {"success": result.group("success"), "count": result.group("count")}
        stat = self.rx_stat.search(ping)
        if stat:
            r.update(
                {
                    "min": stat.group("min"),
                    "avg": stat.group("avg"),
                    "max": stat.group("max"),
                    "mdev": stat.group("mdev"),
                }
            )
        return cast("Ping", r)
