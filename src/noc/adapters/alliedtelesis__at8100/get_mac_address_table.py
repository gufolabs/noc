# ---------------------------------------------------------------------
# AlliedTelesis.AT8100.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import AlliedTelesisAT8100Profile


class Script(BaseGetMACAddressTable[AlliedTelesisAT8100Profile]):
    name = "AlliedTelesis.AT8100.get_mac_address_table"

    rx_line = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+(?P<interfaces>\S+)\s+"
        r"(?P<mac>[\.0-9a-f]+)\s+\S+\s+(?P<type>\w+)\s*\n",
        re.MULTILINE,
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show mac address-table"
        if interface is not None:
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        r = []
        v = self.cli(cmd)
        for match in self.rx_line.finditer(v):
            if mac is not None and mac != match.group("mac"):
                continue
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("interfaces")],
                    "type": {"dynamic": "D", "static": "S"}[match.group("type")],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
