# ---------------------------------------------------------------------
# H3C.VRP.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
# NOC Modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import H3CVRPProfile


class Script(BaseGetVlans[H3CVRPProfile]):
    name = "H3C.VRP.get_vlans"

    rx_vlan_line_vrp3 = re.compile(
        r"^\sVLAN ID:\s+?(?P<vlan_id>\d{1,4})\n.*?Name:\s+(?P<name>.*?)\n.*?(\n\n|$)",
        re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )

    def execute_cli(self, **kwargs) -> list[GetVlansItem]:
        vlans = self.cli("display vlan all")
        return cast(
            "list[GetVlansItem]",
            [
                {"vlan_id": int(match.group("vlan_id")), "name": match.group("name")}
                for match in self.rx_vlan_line_vrp3.finditer(vlans)
            ],
        )
