# ---------------------------------------------------------------------
# Siklu.EH.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import SikluEHProfile


class Script(BaseGetMACAddressTable[SikluEHProfile]):
    name = "Siklu.EH.get_mac_address_table"

    def execute(self, **kwargs: Any) -> list[GetMACAddressTableItem]:
        v = self.cli("show fdb-table all")
        r = []
        for l in v.splitlines():
            parts = l.split()
            if parts and parts[0] == "s1" and (parts[-1] == "learned" or parts[-2] == "learned"):
                # for 6.8.0 parts[-2]:
                # component-id  fdb-id  mac-addr bridge-port  status  quota
                r.append({"vlan_id": 1, "mac": parts[2], "interfaces": [parts[3]], "type": "D"})
        return cast("list[GetMACAddressTableItem]", r)
