# ---------------------------------------------------------------------
# Symbol.AP.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import SymbolAPProfile


class Script(BaseGetMACAddressTable[SymbolAPProfile]):
    name = "Symbol.AP.get_mac_address_table"

    rx_mac = re.compile(
        r"^\d+\s+(?P<vlan_id>\d+)\s+(?P<interface>\S+)\s+(?P<mac>\S+)\s+forward", re.MULTILINE
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        c = self.cli("show mac-address-table")
        r.extend(
            {
                "vlan_id": match.group("vlan_id"),
                "mac": match.group("mac"),
                "interfaces": [match.group("interface")],
                "type": "D",
            }
            for match in self.rx_mac.finditer(c)
        )
        return cast("list[GetMACAddressTableItem]", r)
