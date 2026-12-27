# ---------------------------------------------------------------------
# Raisecom.ROS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import RaisecomROSProfile


class Script(BaseGetChassisID[RaisecomROSProfile]):
    name = "Raisecom.ROS.get_chassis_id"
    cache = True

    rx_mac_search = re.compile(
        r"(System MacAddress is|System MacAddress|System MAC Address|System MacAddress( is)?)\s*:\s*(?P<mac>\S+)\s*\n"
    )

    def execute_cli(self, **kwargs: Any):
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_mac_search, v)
        return {
            "first_chassis_mac": match.group("mac"),
            "last_chassis_mac": match.group("mac"),
        }
