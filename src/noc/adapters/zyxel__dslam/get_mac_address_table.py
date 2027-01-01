# ---------------------------------------------------------------------
# Zyxel.DSLAM.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import ZyxelDSLAMProfile


class Script(BaseGetMACAddressTable[ZyxelDSLAMProfile]):
    name = "Zyxel.DSLAM.get_mac_address_table"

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
    rx_mac = re.compile(r"^\s*\d+\s+(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s*", re.MULTILINE)

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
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
            macs = self.cli("statistics mac")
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
        return cast("list[GetMACAddressTableItem]", r)
