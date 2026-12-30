# ---------------------------------------------------------------------
# Eltex.MA4000.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.text import parse_table

from .profile import EltexMA4000Profile


class Script(BaseGetMACAddressTable[EltexMA4000Profile]):
    name = "Eltex.MA4000.get_mac_address_table"

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        cmd = "show mac"
        if interface is not None:
            cmd += f" interface {interface}"
        else:
            cmd += " all"
        t = parse_table(self.cli(cmd))
        r.extend({"vlan_id": int(i[1]), "mac": i[2], "interfaces": [i[3]], "type": "D"} for i in t)
        return cast("list[GetMACAddressTableItem]", r)
