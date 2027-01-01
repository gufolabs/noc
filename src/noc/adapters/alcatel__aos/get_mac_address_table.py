# ----------------------------------------------------------------------
# Alcatel.AOS.get_mac_address_table
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import AlcatelAOSProfile


class Script(BaseGetMACAddressTable[AlcatelAOSProfile]):
    name = "Alcatel.AOS.get_mac_address_table"
    TIMEOUT = 600

    rx_line = re.compile(
        r"^(\s*VLAN)?\s+(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s+(?P<type>\S+)"
        r"\s+\S+\s+\S+\s+(?P<interfaces>\S+)",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        v = self.cli("show mac-address-table")
        r = []
        for match in self.rx_line.finditer(v):
            mac = match.group("mac")
            if mac == "*":
                continue
            iface = match.group("interfaces")
            if iface.startswith("0/"):
                # LAG 0/1 -> Ag 1
                iface = f"Ag {iface[2:]}"
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": mac,
                    "interfaces": [iface],
                    "type": {"learned": "D", "permanent": "S"}[match.group("type").lower()],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
