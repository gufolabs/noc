# ---------------------------------------------------------------------
# Eltex.ESR.get_mac_address_table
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

from .profile import EltexESRProfile


class Script(BaseGetMACAddressTable[EltexESRProfile]):
    name = "Eltex.ESR.get_mac_address_table"

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        c = self.cli("show mac address-table")
        for vlan_id, mac, port, mtype in parse_table(c, footer=r"\d+ valid mac entries"):
            r.append(
                {
                    "vlan_id": vlan_id,
                    "mac": mac,
                    "interfaces": [port],
                    "type": {"dynamic": "D", "static": "S", "permanent": "S", "self": "S"}[
                        mtype.lower()
                    ],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
