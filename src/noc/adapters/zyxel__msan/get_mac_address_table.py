# ---------------------------------------------------------------------
# Zyxel.MSAN.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import ZyxelMSANProfile


class Script(BaseGetMACAddressTable[ZyxelMSANProfile]):
    name = "Zyxel.MSAN.get_mac_address_table"
    always_prefer = "S"

    rx_line = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s+(?P<interface>.+)\s*$", re.MULTILINE
    )
    rx_port = re.compile(
        r"^Port: (?P<interface>\S+)\n"
        r"^index  vid mac\n"
        r"^----- ---- -----------------\n"
        r"(?P<macs>(^\s*\d+\s+(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s*\n)+)",
        re.MULTILINE,
    )
    rx_port2 = re.compile(r"^(?P<interface>(?:up|slot)\d+)\s+(?P<mac>\S+)", re.MULTILINE)
    rx_mac = re.compile(r"^\s*\d+\s+(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s*", re.MULTILINE)

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs
    ) -> list[GetMACAddressTableItem]:
        r = []
        cmd = "show mac"
        if mac is not None:
            cmd += f" {mac}"
        if (interface is not None) and (interface.lower().startswith("enet")):
            cmd += f" {interface}"
        if vlan is not None:
            cmd += f" vid {vlan}"
        try:
            macs = self.cli(cmd)
            for match in self.rx_line.finditer(macs):
                iface = match.group("interface").replace(" ", "")
                r.append(
                    {
                        "vlan_id": match.group("vlan_id"),
                        "mac": match.group("mac"),
                        "interfaces": [self.profile.convert_interface_name(iface)],
                        "type": "D",
                    }
                )
        except self.CLISyntaxError:
            try:
                macs = self.cli("statistics mac")
            except self.CLISyntaxError:
                return []
            for match in self.rx_port.finditer(macs):
                port = self.profile.convert_interface_name(match.group("interface"))
                r.extend(
                    {
                        "vlan_id": match1.group("vlan_id"),
                        "mac": match1.group("mac"),
                        "interfaces": [port],
                        "type": "D",
                    }
                    for match1 in self.rx_mac.finditer(match.group("macs"))
                )
            if not r:
                macs = self.cli("statistics mac show")
                r.extend(
                    {
                        "vlan_id": 1,
                        "mac": match.group("mac"),
                        "interfaces": [match.group("interface")],
                        "type": "D",
                    }
                    for match in self.rx_port2.finditer(macs)
                )
        return cast("list[GetMACAddressTableItem]", r)
