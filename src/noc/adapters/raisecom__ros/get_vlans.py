# ---------------------------------------------------------------------
# Raisecom.ROS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import RaisecomROSProfile


class Script(BaseGetVlans[RaisecomROSProfile]):
    name = "Raisecom.ROS.get_vlans"

    rx_vlan = re.compile(r"^\s*(?P<vlan_id>\d+)\s+(?P<name>\S+).+\n", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        for match in self.rx_vlan.finditer(self.cli("show vlan")):
            if match.group("vlan_id") == "1":
                continue
            r.append(match.groupdict())
        return cast("list[GetVlansItem]", r)
