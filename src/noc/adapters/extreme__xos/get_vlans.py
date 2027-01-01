# ---------------------------------------------------------------------
# Extreme.XOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import ExtremeXOSProfile

rx_vlan_line = re.compile(r"^(?P<name>\S+)\s+(?P<vlan_id>\d{1,4})\s")


class Script(BaseGetVlans[ExtremeXOSProfile]):
    name = "Extreme.XOS.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("show vlan")
        r = []
        for l in vlans.split("\n"):
            match = rx_vlan_line.match(l.strip())
            if match:
                name = match.group("name")
                vlan_id = int(match.group("vlan_id"))
                r.append({"vlan_id": vlan_id, "name": name})
        return cast("list[GetVlansItem]", r)
