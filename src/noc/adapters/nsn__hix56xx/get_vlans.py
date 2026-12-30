# ---------------------------------------------------------------------
# NSN.hiX56xx.get_vlans
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import NSNhiX56xxProfile


class Script(BaseGetVlans[NSNhiX56xxProfile]):
    name = "NSN.hiX56xx.get_vlans"
    cache = True

    rx_vlan = re.compile(r"^\s(?P<vlan_id>\d+)\s+\|\s+(?P<name>\S+)$", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("show vlan properties", cached=True)
        for match in self.rx_vlan.finditer(v):
            if match.group("name") == "<noname>":
                r.append({"vlan_id": match.group("vlan_id")})
            else:
                r.append(match.groupdict())
        return cast("list[GetVlansItem]", r)
