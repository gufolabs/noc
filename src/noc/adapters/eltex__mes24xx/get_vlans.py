# ---------------------------------------------------------------------
# Eltex.MES24xx.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import EltexMES24xxProfile


class Script(BaseGetVlans[EltexMES24xxProfile]):
    name = "Eltex.MES24xx.get_vlans"

    rx_vlan_id = re.compile(r"^Vlan ID\s+: (?P<vlan_id>\d+)\s*\n", re.MULTILINE)
    rx_vlan_name = re.compile(r"^Name\s+: (?P<name>\S+)\s*\n", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        for vlan in self.cli("show vlan", cached=True).split("---"):
            match = self.rx_vlan_id.search(vlan)
            if match:
                vlan_id = match.group("vlan_id")
                match = self.rx_vlan_name.search(vlan)
                if match:
                    r.append({"vlan_id": vlan_id, "name": match.group("name")})
                else:
                    r.append({"vlan_id": vlan_id})
        return cast("list[GetVlansItem]", r)
