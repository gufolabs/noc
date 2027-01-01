# ---------------------------------------------------------------------
# Dell.Powerconnect62xx.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import DellPowerconnect62xxProfile


class Script(BaseGetMACAddressTable[DellPowerconnect62xxProfile]):
    name = "Dell.Powerconnect62xx.get_mac_address_table"
    rx_line = re.compile(
        r"^(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s+(?P<interface>\S+)\s+(?P<type>\S+)\s*$",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show bridge address-table"
        if interface is not None:
            cmd += f" ethernet {interface}"
        if vlan is not None:
            cmd += f" vlan {int(vlan)}"
        r = []
        for match in self.rx_line.finditer(self.cli(cmd)):
            r_mac = match.group("mac")
            if (mac is not None) and (r_mac != mac):
                continue
            interface = match.group("interface")
            if interface == "cpu":
                continue
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": r_mac,
                    "interfaces": [interface],
                    "type": {"dynamic": "D", "static": "S"}[match.group("type").lower()],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
