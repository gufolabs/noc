# ---------------------------------------------------------------------
# Vitesse.VSC.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import VitesseVSCProfile


class Script(BaseGetVlans[VitesseVSCProfile]):
    name = "Vitesse.VSC.get_vlans"

    rx_vlan = re.compile(r"^\s*(?P<vlan_id>\d+)\s{2,5}(?P<name>\S*)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        for match in self.rx_vlan.finditer(self.cli("show vlan")):
            vlan_id = int(match.group("vlan_id"))
            if vlan_id == 1:
                continue
            name = match.group("name")
            if name:
                r.append({"vlan_id": vlan_id, "name": name})
            else:
                r.append({"vlan_id": vlan_id})
        return cast("list[GetVlansItem]", r)
