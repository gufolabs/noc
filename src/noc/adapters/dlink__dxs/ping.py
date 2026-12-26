# ---------------------------------------------------------------------
# DLink.DxS.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.ping import BasePing, Ping
from noc.core.text import ensure_search

from .profile import DLinkDxSProfile


class Script(BasePing[DLinkDxSProfile]):
    name = "DLink.DxS.ping"
    rx_result = re.compile(
        r"^\s*Packets: Sent =\s*(?P<count>\d+), Received =\s*(?P<success>\d+), Lost =\s*\d+",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    # DES-1210-28/ME
    rx_result_des1210 = re.compile(
        r"(?P<count>\d+)\s+Packets Transmitted,\s+(?P<success>\d+)\s+Packets Received,\s+\d+%\s+Packets Loss",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, *args, **kwargs
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" times {int(count)}"
        else:
            cmd += " times 5"
        if source_address:
            cmd += f" source_ip {source_address}"
        # Not implemented, may be in future firmware revisions ?
        # if size:
        #    cmd+=" size %d"%int(size)
        # if df:
        #    cmd+=" df-bit"
        r = self.cli(cmd)
        rx = self.find_re([self.rx_result, self.rx_result_des1210], r)
        match = ensure_search(rx, r)
        return {"success": int(match.group("success")), "count": int(match.group("count"))}
