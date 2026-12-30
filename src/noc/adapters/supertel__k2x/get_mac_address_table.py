# ---------------------------------------------------------------------
# Supertel.K2X.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import SupertelK2XProfile


class Script(BaseGetMACAddressTable[SupertelK2XProfile]):
    name = "Supertel.K2X.get_mac_address_table"

    rx_line = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s+(?P<interfaces>\S+)\s+(?P<type>\S+)\s*$",
        re.MULTILINE,
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []

        # Fallback to CLI
        cmd = "show bridge address-table"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        if interface is not None:
            if interface[:1] == "g":
                cmd += f" ethernet {interface}"
            elif interface[:2] == "ch":
                cmd += f" port-channel {interface}"
        if mac is not None:
            cmd += f" address {self.profile.convert_mac(mac)}"
        for match in self.rx_line.finditer(self.cli(cmd)):
            interfaces = match.group("interfaces")
            if interfaces == "0":
                continue
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [interfaces],
                    "type": {"dynamic": "D", "static": "S", "permanent": "S", "self": "S"}[
                        match.group("type").lower()
                    ],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
