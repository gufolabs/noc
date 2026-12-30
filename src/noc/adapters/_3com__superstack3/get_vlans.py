# ----------------------------------------------------------------------
# 3Com.SuperStack3.get_vlans
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import _3ComSuperStack3Profile


class Script(BaseGetVlans[_3ComSuperStack3Profile]):
    name = "3Com.SuperStack3.get_vlans"

    rx_vlan = re.compile(r"^\s*(?P<vlan_id>\d+)\s+(?P<name>\S+)?\s*\n", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("bridge vlan summary all")
        r = []
        for match in self.rx_vlan.finditer(vlans):
            if match.group("vlan_id") == "1":
                continue
            if match.group("name"):
                r.append(
                    {"vlan_id": int(match.group("vlan_id")), "name": match.group("name").strip()}
                )
            else:
                r.append({"vlan_id": int(match.group("vlan_id"))})
        return cast("list[GetVlansItem]", r)
