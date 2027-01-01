# ---------------------------------------------------------------------
# ZTE.ZXDSL98xx.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import ZTEZXDSL98xxProfile


class Script(BaseGetMACAddressTable[ZTEZXDSL98xxProfile]):
    name = "ZTE.ZXDSL98xx.get_mac_address_table"

    rx_line = re.compile(
        r"^\s*(?P<mac>([0-9a-f ]{2}:){5}[0-9a-f ]{2})\s{2,}(?P<vlan_id>\d+)\s+"
        r"(?P<interface>\d+\S+)\s+\d+\s*\n",
        re.MULTILINE,
    )
    rx_line_9806h = re.compile(
        r"^\s*(?P<interface>\d+/\d+)\s+(?P<mac>([0-9A-F]{2}-){5}[0-9A-F]{2})\s+"
        r"(?P<vlan_id>\d+)\s+",
        re.MULTILINE,
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        if self.is_9806h:
            v = self.cli("show mac-address-table")
            rx_line = self.rx_line_9806h
        else:
            v = self.cli("show fdb")
            rx_line = self.rx_line
        return cast(
            "list[GetMACAddressTableItem]",
            [
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac").replace(" ", ""),
                    "interfaces": [match.group("interface")],
                    "type": "D",
                }
                for match in rx_line.finditer(v)
            ],
        )
