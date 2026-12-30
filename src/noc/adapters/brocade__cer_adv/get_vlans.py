# ---------------------------------------------------------------------
# Brocade.CER-ADV.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import BrocadeCERADVProfile


class Script(BaseGetVlans[BrocadeCERADVProfile]):
    """
    Brocade.CER-ADV.get_vlans
    """

    name = "Brocade.CER-ADV.get_vlans"
    rx_vlan_line = re.compile(
        "^\\S+\\s(?P<vlan_id>\\d+)\\,\\sName\\s(?P<name>[A-Za-z0-9\\-\\_]+?),.+$"
    )

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("show vlan")
        r = []
        for l in vlans.splitlines():
            match = self.rx_vlan_line.match(l.strip())
            if match:
                vlan_id = int(match.group("vlan_id"))
                name = match.group("name")
                if name == "[None]":
                    r.append({"vlan_id": vlan_id})
                else:
                    r.append({"vlan_id": vlan_id, "name": name})

        return cast("list[GetVlansItem]", r)
