# ---------------------------------------------------------------------
# AlliedTelesis.AT8500.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# coded by azhur
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import AlliedTelesisAT8500Profile


class Script(BaseGetMACAddressTable[AlliedTelesisAT8500Profile]):
    name = "AlliedTelesis.AT8500.get_mac_address_table"
    rx_line = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+(?P<mac>[:0-9a-fA-F]+)\s+"
        r"(?P<interfaces>\d+)\s+(?P<type>[\(\)\,\-\w\s]+)$"
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show switch fdb"
        if mac is not None:
            cmd += f" address={mac}"
        if interface is not None:
            cmd += f" port(s)={interface}"
        if vlan is not None:
            cmd += f" vlan={vlan}"
        self.cli("terminal datadump")
        vlans = self.cli(cmd)
        vlans = self.strip_first_lines(vlans, 4)
        r = []
        for l in vlans.split("\n"):
            match = self.rx_line.match(l.strip())
            if match:
                r.append(
                    {
                        "vlan_id": match.group("vlan_id"),
                        "mac": match.group("mac"),
                        "interfaces": [match.group("interfaces")],
                        "type": {
                            "Dynamic": "D",
                            "Static": "S",
                            "Static (fixed,non-aging)": "S",
                            "Multicast": "M",
                        }[match.group("type")],
                    }
                )
        return cast("list[GetMACAddressTableItem]", r)
