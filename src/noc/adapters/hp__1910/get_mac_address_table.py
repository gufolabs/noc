# ---------------------------------------------------------------------
# HP.1910.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import HP1910Profile


class Script(BaseGetMACAddressTable[HP1910Profile]):
    name = "HP.1910.get_mac_address_table"

    always_prefer = "C"

    rx_line = re.compile(
        r"^(?P<mac>\S+)\s+(?P<vlan_id>\d+)\s+(?P<type>\S+)\s+(?P<interfaces>\S+)\s+\S+$",
        re.MULTILINE,
    )

    def execute_snmp(
        self, interface=None, vlan=None, mac=None, **kwargs
    ) -> list[GetMACAddressTableItem]:
        # No mac adresses....
        raise NotImplementedError

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []

        # Fallback to CLI
        cmd = "display mac-address"
        if mac is not None:
            mac = self.profile.convert_mac(mac)
            mac = mac.replace(":", "")
            mac = mac[0:4] + "-" + mac[4:8] + "-" + mac[8:]
            cmd += f" {mac}"
        if interface is not None:
            interface = interface.replace("Po ", "Bridge-Aggregation")
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        for match in self.rx_line.finditer(self.cli(cmd)):
            iface = match.group("interfaces")
            iface = iface.replace("GigabitEthernet", "Gi ")
            iface = iface.replace("Bridge-Aggregation", "Po ")
            if iface == "0":
                continue
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [iface],
                    "type": {"learned": "D", "static": "S", "permanent": "S", "self": "S"}[
                        match.group("type").lower()
                    ],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
