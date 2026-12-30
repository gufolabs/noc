# ---------------------------------------------------------------------
# Qtech.QSW8200.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import QtechQSW8200Profile


class Script(BaseGetMACAddressTable[QtechQSW8200Profile]):
    name = "Qtech.QSW8200.get_mac_address_table"

    rx_line = re.compile(
        r"^(?P<mac>\S+\.\S+\.\S+)\s+(?P<iface>\S+)\s+(?P<vlan_id>\d+)\s+(?P<type>\S+)",
        re.MULTILINE,
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        cmd = "show mac-address "
        if mac is not None:
            cmd += f"{mac}"
        else:
            cmd += "all"
        for match in self.rx_line.finditer(self.cli(cmd)):
            m = {
                "vlan_id": match.group("vlan_id"),
                "mac": match.group("mac"),
                "interfaces": [match.group("iface")],
                "type": {"dynamic": "D", "static": "S"}[match.group("type").lower()],
            }
            r.append(m)
        return cast("list[GetMACAddressTableItem]", r)
