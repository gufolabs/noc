# ---------------------------------------------------------------------
# Zyxel.MSAN.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import ZyxelMSANProfile


class Script(BasePing[ZyxelMSANProfile]):
    name = "Zyxel.MSAN.ping"

    rx_result = re.compile(r"^\s*(ip: ping - )?reply (received )?from", re.MULTILINE)
    rx_result1 = re.compile(r"^\s*(?P<sent>\d+)\s+(?P<recv>\d+)\s+\d+\s+\d+\s+\d+", re.MULTILINE)

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ip ping {address}"
        if count:
            cmd += f" {int(count)}"
        else:
            count = 3
        c = self.cli(cmd)
        match = self.rx_result.search(c)
        if match:
            success = count
        else:
            match = self.rx_result1.findall(c)
            if match:
                success = match[-1][1]
            else:
                success = 0
        return {"success": int(success), "count": int(count)}
