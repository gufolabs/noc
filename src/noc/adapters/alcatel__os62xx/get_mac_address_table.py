# ----------------------------------------------------------------------
# Alcatel.OS62xx.get_mac_address_table
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.text import parse_table

from .profile import AlcatelOS62xxProfile


class Script(BaseGetMACAddressTable[AlcatelOS62xxProfile]):
    name = "Alcatel.OS62xx.get_mac_address_table"

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show bridge address-table"
        if vlan:
            cmd += f" vlan {int(vlan)}"
        if mac:
            cmd += f" address {mac}"
        if interface:
            if interface.lower().startswith("po"):
                cmd += f" port-channel {interface}"
            else:
                cmd += f" ethernet {interface}"
        r = []
        for v, m, port, type in parse_table(self.cli(cmd)):
            r.append(
                {
                    "vlan_id": v,
                    "mac": m,
                    "interfaces": [port],
                    "type": {"dynamic": "D", "static": "S"}[type.lower()],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
