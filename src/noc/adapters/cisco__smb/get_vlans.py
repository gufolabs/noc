# ----------------------------------------------------------------------
# Cisco.SMB.get_vlans
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import CiscoSMBProfile


class Script(BaseGetVlans[CiscoSMBProfile]):
    name = "Cisco.SMB.get_vlans"

    rx_vlan_line = re.compile(r"^\s*(?P<vlan_id>\d{1,4})\s+(?P<name>\S+)\s+", re.MULTILINE)

    def extract_vlans(self, data):
        return [
            {"vlan_id": int(match.group("vlan_id")), "name": match.group("name")}
            for match in self.rx_vlan_line.finditer(data)
        ]

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("show vlan")
        return self.extract_vlans(vlans)
