# ---------------------------------------------------------------------
# Eltex.MES5448.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.text import parse_table

from .profile import EltexMES5448Profile


class Script(BaseGetMACAddressTable[EltexMES5448Profile]):
    name = "Eltex.MES5448.get_mac_address_table"

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        cmd = "show mac-addr-table"
        if mac is not None:
            cmd += f" {mac}"
        if interface is not None:
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        r.extend(
            {
                "vlan_id": i[0],
                "mac": i[1],
                "interfaces": [i[2]],
                "type": {"Learned": "D", "Management": "C"}[i[4]],
            }
            for i in parse_table(self.cli(cmd))
        )
        return cast("list[GetMACAddressTableItem]", r)
