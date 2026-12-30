# ----------------------------------------------------------------------
# 3Com.SuperStack3_4400.get_mac_address_table
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import _3ComSuperStack34400Profile


class Script(BaseGetMACAddressTable[_3ComSuperStack34400Profile]):
    name = "3Com.SuperStack3_4400.get_mac_address_table"

    rx_line = re.compile(
        r"Unit\s+(?P<unit>\d+)\s+Port\s+(?P<port>\d+)\s+"
        r"(?P<mac>\S+)\s+(?P<vlan_id>\d+)\s+(?P<type>Yes|No)\s*\n",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        cmd = "bridge addressDatabase"
        if interface is not None:
            cmd += f" summary {interface}"
        else:
            cmd += " summary all"
        if mac is not None:
            cmd = f" find {self.profile.convert_mac(mac)}"
        v = self.cli(cmd)
        for match in self.rx_line.finditer(v):
            vid = int(match.group("vlan_id"))
            if vlan is None or vid == vlan:
                interface = f"{match.group('unit')}:{match.group('port')}"
                r.append(
                    {
                        "vlan_id": vid,
                        "mac": match.group("mac"),
                        "interfaces": [interface],
                        "type": {"no": "D", "yes": "S"}[match.group("type").lower()],
                    }
                )
        return cast("list[GetMACAddressTableItem]", r)
