# ---------------------------------------------------------------------
# Intracom.UltraLink.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import IntracomUltraLinkProfile


class Script(BaseGetMACAddressTable[IntracomUltraLinkProfile]):
    name = "Intracom.UltraLink.get_mac_address_table"

    rx_mac = re.compile(r"\d+\s+(?P<port>\S+)\s+(?P<vlan>\d+)\s+(?P<mac>\S+)")

    def execute_cli(self, **kwargs) -> list[GetMACAddressTableItem]:
        fdb = []
        cli = self.cli("get fdb dynamic")
        fdb.extend(
            {
                "vlan_id": match.group("vlan"),
                "mac": match.group("mac"),
                "interfaces": [match.group("port")],
                "type": "D",
            }
            for match in self.rx_mac.finditer(cli)
        )
        cli = self.cli("get fdb static")
        fdb.extend(
            {
                "vlan_id": match.group("vlan"),
                "mac": match.group("mac"),
                "interfaces": [match.group("port")],
                "type": "S",
            }
            for match in self.rx_mac.finditer(cli)
        )
        return cast("list[GetMACAddressTableItem]", fdb)
