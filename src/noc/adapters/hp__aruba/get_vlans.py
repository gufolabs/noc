# ---------------------------------------------------------------------
# HP.Aruba.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import HPArubaProfile


class Script(BaseGetVlans[HPArubaProfile]):
    name = "HP.Aruba.get_vlans"

    rx_vlan = re.compile(r"^(?P<vlan>\d+)\s+(?P<name>\S+)\s+", re.MULTILINE)

    def execute_cli(self, **kwargs) -> list[GetVlansItem]:
        r = []
        v = self.cli("show vlan", cached=True)
        for vlan, name in self.rx_vlan.findall(v):
            r.append(
                {
                    "vlan_id": vlan,
                    "name": name,
                }
            )
        return cast("list[GetVlansItem]", r)
