# ---------------------------------------------------------------------
# Upvel.UP.ping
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

from .profile import UpvelUPProfile


class Script(BasePing[UpvelUPProfile]):
    name = "Upvel.UP.ping"
    rx_result = re.compile(r"Sent (?P<count>\d+) packets, received (?P<success>\d+) OK, \d+ bad")

    def execute_cli(
        self, address=None, count=None, source_address=None, size=None, **kwargs: Any
    ) -> Ping:
        if is_ipv4(address or ""):
            cmd = f"ping ip {address}"
        elif is_ipv6(address or ""):
            cmd = f"ping ipv6 {address}"
        if count:
            cmd += f" repeat {int(count)}"
        if size:
            cmd += f" size {int(size)}"
        s = self.cli(cmd)
        match = self.ensure_search(self.rx_result, s)
        return cast("Ping", match.groupdict())
