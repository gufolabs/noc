# ---------------------------------------------------------------------
# Raisecom.ROS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import RaisecomROSProfile


class Script(BaseGetMACAddressTable[RaisecomROSProfile]):
    name = "Raisecom.ROS.get_mac_address_table"

    rx_line = re.compile(
        r"^(?P<mac>[0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4})\s+"
        r"(?P<interface>(?:P|PC|port|gigaethernet1/1/)?\d+)\s+"
        r"(?P<vlan_id>\d+)\s*(?P<type>Hit|Static|dynamic)",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        if not self.is_iscom2624g:
            v = self.cli("show mac-address-table l2-address")
        else:
            v = self.cli("show mac-address all")
        return cast(
            "list[GetMACAddressTableItem]",
            [
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("interface")],
                    "type": {"hit": "D", "dynamic": "D", "static": "S"}[
                        match.group("type").lower()
                    ],
                }
                for match in self.rx_line.finditer(v)
            ],
        )
