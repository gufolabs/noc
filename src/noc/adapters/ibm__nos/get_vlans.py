# ---------------------------------------------------------------------
# IBM.NOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import IBMNOSProfile


class Script(BaseGetVlans[IBMNOSProfile]):
    name = "IBM.NOS.get_vlans"
    #
    # Extract vlan information
    #
    rx_vlan_line = re.compile(r"^(?P<vlan_id>\d{1,4})\s+(?P<name>.+?)\s+(?:ena|dis)", re.MULTILINE)

    def extract_vlans(self, data):
        return [
            {"vlan_id": int(match.group("vlan_id")), "name": match.group("name")}
            for match in self.rx_vlan_line.finditer(data)
        ]

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("show vlan")
        return self.extract_vlans(vlans)
