# ---------------------------------------------------------------------
# GWD.GFA.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import GWDGFAProfile


class Script(BaseGetMACAddressTable[GWDGFAProfile]):
    name = "GWD.GFA.get_mac_address_table"

    rx_mac = re.compile(
        r"^(?:\s+|\*)(?P<mac>\S+)\s+(?P<vlan>\S+)\s+(?P<port>(?:\d+/\d+|CPU))\s*(?:Static)?\s*\n",
        re.MULTILINE,
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        v = self.scripts.get_vlans()
        vlans = {}
        for i in v:
            vlans[i["name"]] = i["vlan_id"]
        c = "show forward-entry"
        if mac is not None:
            c += f" mac {mac}"
        if vlan is not None:
            for i in v:
                if i["vlan_id"] == vlan:
                    c += f" vlan {i['name']}"
                    break
        v = self.cli(c, cached=True)
        r.extend(
            {
                "vlan_id": vlans[match.group("vlan")],
                "mac": match.group("mac"),
                "interfaces": [match.group("port")],
                "type": "C" if match.group("port") == "CPU" else "D",
            }
            for match in self.rx_mac.finditer(v)
        )
        return cast("list[GetMACAddressTableItem]", r)
