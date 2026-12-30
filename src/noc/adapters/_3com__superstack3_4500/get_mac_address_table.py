# ----------------------------------------------------------------------
# 3Com.SuperStack3_4500.get_mac_address_table
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import _3ComSuperStack34500Profile


class Script(BaseGetMACAddressTable[_3ComSuperStack34500Profile]):
    name = "3Com.SuperStack3_4500.get_mac_address_table"

    rx_line = re.compile(
        r"^(?P<mac>\S+)\s+(?P<vlan_id>\d+)\s+"
        r"(?P<type>learned|static|permanent|self)\s+(?P<interfaces>\S+)\s+\S+",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        cmd = "display mac-address"
        if mac is not None:
            cmd += f" {mac}"
        if interface is not None:
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        for match in self.rx_line.finditer(self.cli(cmd)):
            iface = match.group("interfaces")
            # if iface == '0':
            #    continue
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [iface],
                    "type": {"learned": "D", "static": "S", "permanent": "S", "self": "C"}[
                        match.group("type").lower()
                    ],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
