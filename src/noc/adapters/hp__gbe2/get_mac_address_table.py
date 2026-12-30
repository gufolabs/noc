# ---------------------------------------------------------------------
# HP.GbE2.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.text import parse_table

from .profile import HPGbE2Profile


class Script(BaseGetMACAddressTable[HPGbE2Profile]):
    name = "HP.GbE2.get_mac_address_table"

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "/info/l2/fdb"
        if vlan:
            cmd += f"/vlan {int(vlan)}"
            svlan = str(vlan)
        elif mac:
            cmd += f"/find {mac}"
        elif interface:
            cmd += f"/port {interface}"
        else:
            cmd += "/dump"
        r = []
        for m, v, port, trk, state in parse_table(self.cli(cmd)):
            if not m:
                continue
            if (not mac or m.upper() == mac) and (not vlan or v == svlan):
                p = trk or port
                if interface and interface != p:
                    continue
                if v == "4095":  # Built-in vlans on port 19
                    continue
                r.append({"vlan_id": v, "mac": m, "interfaces": [p], "type": "D"})
        return cast("list[GetMACAddressTableItem]", r)
