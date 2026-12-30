# ---------------------------------------------------------------------
# Alstec.MSPU.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import AlstecMSPUProfile


class Script(BasePing[AlstecMSPUProfile]):
    name = "Alstec.MSPU.ping"

    rx_line = re.compile(r"(?P<count>\d+) packets transmitted, (?P<success>\d+) received,")

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, vrf=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if count is not None:
            cmd += f" count {int(count)}"
        else:
            cmd += " count 5"
        if size is not None:
            cmd += f" size {int(size)}"
        match = self.ensure_search(self.rx_line, self.cli(cmd))
        return cast("Ping", match.groupdict())
