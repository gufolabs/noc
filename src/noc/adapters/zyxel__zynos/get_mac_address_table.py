# ---------------------------------------------------------------------
# Zyxel.ZyNOS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import ZyxelZyNOSProfile


class Script(BaseGetMACAddressTable[ZyxelZyNOSProfile]):
    name = "Zyxel.ZyNOS.get_mac_address_table"

    rx_line = re.compile(
        r"^\s*(?P<interfaces>T?\d+)\s+(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s+(?P<type>\S+)\s*$",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show mac address-table"
        if interface is not None:
            cmd += f" port {interface}"
        elif vlan is not None:
            cmd += f" vlan {vlan}"
        else:
            cmd += " all"
        macs = self.cli(cmd)
        r = []
        for match in self.rx_line.finditer(macs):
            mac_address = match.group("mac")
            if mac is not None and mac.lower() != mac_address:
                continue
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("interfaces")],
                    "type": {"Dynamic": "D", "Static": "S"}[match.group("type")],
                }
            )

        return cast("list[GetMACAddressTableItem]", r)
