# ---------------------------------------------------------------------
# AlliedTelesis.AT8000.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import AlliedTelesisAT8000Profile


class Script(BaseGetMACAddressTable[AlliedTelesisAT8000Profile]):
    name = "AlliedTelesis.AT8000.get_mac_address_table"

    rx_line = re.compile(
        r"^(?P<mac>[:0-9A-F]+)\s+(?P<interfaces>\d+)\s+\S+\s+\S+\s+\S+\s+"
        r"\S+\s+(?P<vlan_id>[1-9][0-9]*)\s+(?P<type>.+)$"
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show switch fdb"
        if mac is not None:
            cmd += f" address {mac}"
        if interface is not None:
            cmd += f" port(s) {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"

        r = []
        v = self.cli(cmd)
        for line in v.split("\n"):
            match = self.rx_line.match(line.strip())
            if match:
                vlan_id = int(match.group("vlan_id"))
                r.append(
                    {
                        "vlan_id": vlan_id,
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
