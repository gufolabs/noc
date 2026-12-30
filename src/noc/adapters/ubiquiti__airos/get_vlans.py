# ---------------------------------------------------------------------
# Ubiquiti.AirOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import UbiquitiAirOSProfile


class Script(BaseGetVlans[UbiquitiAirOSProfile]):
    name = "Ubiquiti.AirOS.get_vlans"
    rx_vlan = re.compile(r"vlan.\d+.id=(?P<vlan>\d+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        return cast(
            "list[GetVlansItem]",
            [
                {"vlan_id": int(match.group("vlan"))}
                for match in self.rx_vlan.finditer(self.cli("cat /tmp/system.cfg"))
            ],
        )
