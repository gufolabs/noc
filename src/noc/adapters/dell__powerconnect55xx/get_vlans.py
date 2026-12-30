# ---------------------------------------------------------------------
# Dell.Powerconnect55xx.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import DellPowerconnect55xxProfile


class Script(BaseGetVlans[DellPowerconnect55xxProfile]):
    name = "Dell.Powerconnect55xx.get_vlans"
    rx_vlan = re.compile(r"^(?P<vlan_id>\d+)\s+(?P<vlan_name>\S+)", re.MULTILINE | re.DOTALL)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        return cast(
            "list[GetVlansItem]",
            [
                {"vlan_id": match.group("vlan_id"), "name": match.group("vlan_name")}
                for match in self.rx_vlan.finditer(self.cli("show vlan"))
            ],
        )
