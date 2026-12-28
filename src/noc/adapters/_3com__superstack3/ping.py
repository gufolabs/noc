# ----------------------------------------------------------------------
# 3Com.SuperStack3.ping
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import _3ComSuperStack3Profile


class Script(BasePing[_3ComSuperStack3Profile]):
    name = "3Com.SuperStack3.ping"

    def execute(self, address, **kwargs: Any) -> Ping:
        v = self.cli(f"protocol ip ping {address}")
        if "No answer from" in v:
            return {"success": 0, "count": 1}
        return {"success": 1, "count": 1}
