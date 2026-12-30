# ----------------------------------------------------------------------
# Alcatel.AOS.get_vlans
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import AlcatelAOSProfile

rx_vlan_line = re.compile(
    r"^\s*(?P<vlan_id>\d{1,4})(\s+\S+){9}\s+o(?:n|ff)\s+(?P<name>\S+(?:\s+\S+)*)\s*$"
)
rx_vlan1_line = re.compile(r"^\s*(?P<vlan_id>\d{1,4})(\s+\S+){9}\s+(?P<name>\S+(?:\s+\S+)*)\s*$")


class Script(BaseGetVlans[AlcatelAOSProfile]):
    name = "Alcatel.AOS.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("show vlan")
        r = []
        for l in vlans.split("\n"):
            match = rx_vlan_line.match(l.strip())
            if match:
                r.append({"vlan_id": int(match.group("vlan_id")), "name": match.group("name")})
            else:
                match = rx_vlan1_line.match(l.strip())
                if match:
                    r.append({"vlan_id": int(match.group("vlan_id")), "name": match.group("name")})
        return cast("list[GetVlansItem]", r)
