# ---------------------------------------------------------------------
# Cisco.CatOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import CiscoCatOSProfile

rx_vlan_line = re.compile(
    r"^(?P<vlan_id>\d{1,4})\s+(?P<name>\S+)\s+\S+\s+\d+(?:\s+(?:\d|-|\/|,)+)?$"
)


class Script(BaseGetVlans[CiscoCatOSProfile]):
    name = "Cisco.CatOS.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("show vlan")
        r = []
        for l in vlans.split("\n"):
            match = rx_vlan_line.match(l.strip())
            if match:
                name = match.group("name")
                vlan_id = int(match.group("vlan_id"))
                if (
                    vlan_id >= 1000
                    and vlan_id <= 1005
                    and name
                    in [
                        "fddi-default",
                        "trcrf-default",
                        "token-ring-default",
                        "fddinet-default",
                        "trbrf-default",
                        "trnet-default",
                    ]
                ):
                    continue
                r.append({"vlan_id": vlan_id, "name": name})
        return cast("list[GetVlansItem]", r)
