# ---------------------------------------------------------------------
# Ericsson.MINI_LINK.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.text import parse_table

from .profile import EricssonMINILINKProfile


class Script(BaseGetMACAddressTable[EricssonMINILINKProfile]):
    name = "Ericsson.MINI_LINK.get_mac_address_table"

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show mac-address-table"
        # if mac is not None:
        #    cmd += " address %s" % mac
        if interface is not None:
            cmd += f" port {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        r = []
        t = parse_table(self.cli_clean(cmd), footer="^Showing")
        r.extend(
            {
                "vlan_id": i[0],
                "mac": i[1],
                "interfaces": [i[3]],
                "type": "D" if i[2] == "learned" else "S",
            }
            for i in t
        )
        return cast("list[GetMACAddressTableItem]", r)
