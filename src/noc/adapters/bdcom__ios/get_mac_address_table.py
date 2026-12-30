# ---------------------------------------------------------------------
# BDCOM.IOS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.mac import MAC
from noc.core.text import parse_table

from .profile import BDCOMIOSProfile


class Script(BaseGetMACAddressTable[BDCOMIOSProfile]):
    name = "BDCOM.IOS.get_mac_address_table"

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show mac address-table"
        if interface is not None:
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        if mac is not None:
            cmd += f" {MAC(mac).to_cisco()}"
        return cast(
            "list[GetMACAddressTableItem]",
            [
                {"vlan_id": i[0], "mac": i[1], "interfaces": [i[3]], "type": "D"}
                for i in parse_table(self.cli(cmd), expand_columns=True)
            ],
        )
