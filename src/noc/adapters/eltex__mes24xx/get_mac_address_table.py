# ---------------------------------------------------------------------
# Eltex.ME24xx.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.text import parse_table

from .profile import EltexMES24xxProfile


class Script(BaseGetMACAddressTable[EltexMES24xxProfile]):
    name = "Eltex.MES24xx.get_mac_address_table"

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        cmd = "show mac-address-table"
        if mac is not None:
            cmd += f" address {mac}"
        if interface is not None:
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        v = self.cli(cmd)
        r.extend(
            {
                "vlan_id": i[0],
                "mac": i[1],
                "interfaces": [i[4]],
                "type": {"Learnt": "D", "Static": "C"}[i[2]],
            }
            for i in parse_table(v, expand_columns=True, max_width=80)
        )
        return cast("list[GetMACAddressTableItem]", r)
