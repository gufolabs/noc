# ---------------------------------------------------------------------
# Eltex.MES24xx.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping
from noc.core.validators import is_ipv4, is_ipv6

from .profile import EltexMES24xxProfile


class Script(BasePing[EltexMES24xxProfile]):
    name = "Eltex.MES24xx.ping"

    rx_result = re.compile(
        r"^(?P<count>\d+) Packets Transmitted, (?P<success>\d+) Packets Received, \d+% Packets Loss",
        re.MULTILINE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        if is_ipv4(address):
            cmd = f"ping ip {address}"
        elif is_ipv6(address):
            cmd = f"ping ipv6 {address}"
        if count:
            cmd += f" count {int(count)}"
        if size:
            cmd += f" size {int(size)}"
        if source_address:
            cmd += f" source {source_address}"
        if df:
            cmd += " df-bit"
        ping = self.cli(cmd)
        match = self.ensure_search(self.rx_result, ping)
        return cast("Ping", {"success": match.group("success"), "count": match.group("count")})
