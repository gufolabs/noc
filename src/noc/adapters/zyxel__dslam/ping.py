# ---------------------------------------------------------------------
# Zyxel.DSLAM.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import ZyxelDSLAMProfile


class Script(BasePing[ZyxelDSLAMProfile]):
    name = "Zyxel.DSLAM.ping"
    rx_result = re.compile(r"^\s*(ip: ping - )?reply (received )?from", re.MULTILINE)

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ip ping {address}"
        if count:
            cmd += f" {int(count)}"
        else:
            count = 3
        match = self.rx_result.search(self.cli(cmd))
        if match:
            success = count
        else:
            success = 0
        return {"success": int(success), "count": int(count)}
