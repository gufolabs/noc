# ---------------------------------------------------------------------
# Cisco.CatOS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import CiscoCatOSProfile

rx_line = re.compile(
    r"^(?P<vlan_id>\d{1,4})\s+(?P<mac>\S+)\s+(?:(?P<type>\S+)\s)?(?P<interfaces>(?:\d|\/|-|,)+)\s+\S+$"
)


class Script(BaseGetMACAddressTable[CiscoCatOSProfile]):
    name = "Cisco.CatOS.get_mac_address_table"

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show cam"
        if mac is not None:
            cmd += f" {self.profile.convert_mac(mac)}"
            if vlan is not None:
                cmd += f" {vlan}"
        elif interface is not None:
            cmd += f" dynamic {interface}"
        elif vlan is not None:
            cmd += f" dynamic {vlan}"
        else:
            cmd += " dynamic"
        vlans = self.cli(cmd)
        r = []
        for l in vlans.split("\n"):
            match = rx_line.match(l.strip())
            if match:
                r.append(
                    {
                        "vlan_id": match.group("vlan_id"),
                        "mac": match.group("mac"),
                        "interfaces": [match.group("interfaces")],
                        "type": "D",
                    }
                )
        return cast("list[GetMACAddressTableItem]", r)
