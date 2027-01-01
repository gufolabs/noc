# ---------------------------------------------------------------------
# Carelink.SWG.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.text import parse_table

from .profile import CarelinkSWGProfile


class Script(BaseGetMACAddressTable[CarelinkSWGProfile]):
    name = "Carelink.SWG.get_mac_address_table"

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        c = self.cli("show mac-address-table")
        for i in parse_table(c, max_width=80):
            mtype = i[0].lower()
            vlan_id = i[1]
            if (vlan is not None) and (vlan != vlan_id):
                continue
            mmac = i[2]
            if (mac is not None) and (mac != mmac):
                continue
            port = i[3]
            if "None" in port:
                continue
            ports = self.expand_rangelist(port.replace(",CPU", ""))
            r.append(
                {
                    "vlan_id": vlan_id,
                    "mac": mmac,
                    "interfaces": ports,
                    "type": {"dynami": "D", "static": "S"}[mtype],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
