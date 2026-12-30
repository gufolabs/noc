# ---------------------------------------------------------------------
# Alstec.7200.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import Alstec7200Profile


class Script(BasePing[Alstec7200Profile]):
    name = "Alstec.7200.ping"

    rx_line = re.compile(
        r"(?P<count>\d+) packets transmitted, "
        r"(?P<success>\d+) packets received, "
        r"\d+% packet loss\n"
        r"round-trip \(msec\) min/avg/max = "
        r"(?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)",
        re.MULTILINE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, vrf=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" count {int(count)}"
        else:
            cmd += " count 5"
        match = self.ensure_search(self.rx_line, self.cli(cmd))
        return cast("Ping", match.groupdict())
