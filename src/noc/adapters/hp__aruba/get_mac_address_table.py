# ---------------------------------------------------------------------
# HP.Aruba.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import HPArubaProfile


class Script(BaseGetMACAddressTable[HPArubaProfile]):
    name = "HP.Aruba.get_mac_address_table"

    rx_mac_table = re.compile(
        r"(?P<mac>\S+)\s+(?P<vlan>\d+)\s+(?P<type>dynamic|static)\s+(?P<port>\S+)"
    )

    def execute_cli(self, **kwargs) -> list[GetMACAddressTableItem]:
        r = []
        v = self.cli("show mac-address-table")
        for mac, vlan, m_type, port in self.rx_mac_table.findall(v):
            r.append(
                {
                    "vlan_id": vlan,
                    "mac": mac,
                    "interfaces": [port],
                    "type": m_type[0].upper(),
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
