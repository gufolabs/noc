# ----------------------------------------------------------------------
# Mellanox.Cumulus.get_mac_address_table
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.validators import is_vlan

from .profile import MellanoxCumulusProfile


class Script(BaseGetMACAddressTable[MellanoxCumulusProfile]):
    name = "Mellanox.Cumulus.get_mac_address_table"

    rx_line = re.compile(
        r"^(?P<iface>\S+)\s+(?P<mac>\S+)\s+(?P<vlan_id>\d+)\s+(?P<type>yes|no)",
        re.MULTILINE,
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        v = self.cli("brctl showmacs bridge")
        for match in self.rx_line.finditer(v):
            if not is_vlan(match.group("vlan_id")):
                # In some cases may be 0
                continue
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("iface")],
                    "type": {"no": "D", "yes": "C"}[match.group("type")],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
