# ---------------------------------------------------------------------
# NSCComm.LPOS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import NSCCommLPOSProfile


class Script(BaseGetMACAddressTable[NSCCommLPOSProfile]):
    name = "NSCComm.LPOS.get_mac_address_table"

    rx_line = re.compile(
        r"^\s+\d+\s+(?P<mac>\S+)\s+(?P<type>\S+)\s+\d+\s+\S\s+(?P<port>\d+)", re.MULTILINE
    )
    types = {"learned": "D"}

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        if self.is_sprinter:
            raise NotImplementedError
        v = self.cli("mapmac -f")
        for match in self.rx_line.finditer(v):
            if match.group("type") in ["mcast", "bcast"]:
                continue
            if match.group("port") != "cpu":
                r.append(
                    {
                        "vlan_id": 1,
                        "mac": match.group("mac"),
                        "interfaces": match.group("port"),
                        "type": self.types[match.group("type")],
                    }
                )
            else:
                r.append(
                    {
                        "vlan_id": 1,
                        "mac": match.group("mac"),
                        "interfaces": match.group("port"),
                        "type": "C",
                    }
                )
        return cast("list[GetMACAddressTableItem]", r)
