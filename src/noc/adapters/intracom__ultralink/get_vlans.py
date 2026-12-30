# ---------------------------------------------------------------------
# Intracom.UltraLink.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import IntracomUltraLinkProfile


class Script(BaseGetVlans[IntracomUltraLinkProfile]):
    name = "Intracom.UltraLink.get_vlans"

    rx_vlan = re.compile(r"^(?P<vid>\d+)\s+(?P<name>\S*)\s*$", re.MULTILINE)

    def execute_cli(self, **kwargs) -> list[GetVlansItem]:
        vlans = []
        cli = self.cli("get bridge vlan")
        for match in self.rx_vlan.finditer(cli):
            vlan_id = int(match.group("vid"))
            name = match.group("name")
            if name == "":
                name = f"VLAN{int(vlan_id)}"
            vlans.append({"vlan_id": vlan_id, "name": name})
        return cast("list[GetVlansItem]", vlans)
