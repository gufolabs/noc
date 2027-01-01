# ----------------------------------------------------------------------
# 3Com.SuperStack3_4500.get_vlans
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import _3ComSuperStack34500Profile


class Script(BaseGetVlans[_3ComSuperStack34500Profile]):
    name = "3Com.SuperStack3_4500.get_vlans"

    rx_vlan = re.compile(r"^\s*VLAN ID: (?P<vlan>\d+)$")
    rx_name = re.compile(r"^\s*Description: (?P<name>.+)$")

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        vlans = self.cli("display vlan all")
        vlans = vlans.splitlines()
        for i in range(len(vlans)):
            match_v = self.rx_vlan.search(vlans[i])
            if match_v:
                i += 1
                while not self.rx_name.search(vlans[i]):
                    i += 1
                match_n = self.ensure_search(self.rx_name, vlans[i])
                r.append({"vlan_id": int(match_v.group("vlan")), "name": match_n.group("name")})
        return cast("list[GetVlansItem]", r)
