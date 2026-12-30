# ---------------------------------------------------------------------
# Cisco.NXOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import CiscoNXOSProfile

rx_vlan_line = re.compile(r"^(?P<vlan_id>\d{1,4})\s+(?P<name>\S+)\s+active")


class Script(BaseGetVlans[CiscoNXOSProfile]):
    name = "Cisco.NXOS.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("show vlan brief | no-more")
        r = []
        for l in vlans.split("\n"):
            match = rx_vlan_line.match(l.strip())
            if match:
                name = match.group("name")
                r.append({"vlan_id": int(match.group("vlan_id")), "name": name})
        return cast("list[GetVlansItem]", r)
