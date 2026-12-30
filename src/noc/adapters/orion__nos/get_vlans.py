# ---------------------------------------------------------------------
# Orion.NOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import OrionNOSProfile


class Script(BaseGetVlans[OrionNOSProfile]):
    name = "Orion.NOS.get_vlans"

    rx_vlan = re.compile(r"^\s*(?P<vlan_id>\d+)\s+(?P<name>\S+)", re.MULTILINE)
    rx_vlan_beta = re.compile(r"^VLAN ID: (?P<vlan_id>\d+)\s*\nName: (?P<name>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        if self.is_beta:
            for match in self.rx_vlan_beta.finditer(self.cli("show vlan detail", cached=True)):
                if match.group("vlan_id") == "1":
                    continue
                r.append(match.groupdict())
            return cast("list[GetVlansItem]", r)

        for match in self.rx_vlan.finditer(self.cli("show vlan")):
            if match.group("vlan_id") == "1":
                continue
            r.append(match.groupdict())
        return cast("list[GetVlansItem]", r)
