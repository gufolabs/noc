# ---------------------------------------------------------------------
# Orion.NOS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import OrionNOSProfile


class Script(BaseGetMACAddressTable[OrionNOSProfile]):
    name = "Orion.NOS.get_mac_address_table"

    rx_line = re.compile(
        r"^\s*(?P<mac>\S+)\s+(?:P?(?P<port>\d+)\s+)?(?P<vlan_id>\d+)\s+\S+\s*\n", re.MULTILINE
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        # "show mac address-table" command do not show port name on some cases
        port_count = self.profile.get_port_count(self)
        for port in range(1, port_count + 1):
            v = self.cli(f"show mac-address-table l2-address port {port}")
            r.extend(
                {
                    "vlan_id": match1.group("vlan_id"),
                    "mac": match1.group("mac"),
                    "interfaces": [port],
                    "type": "D",
                }
                for match1 in self.rx_line.finditer(v)
            )
        return cast("list[GetMACAddressTableItem]", r)
