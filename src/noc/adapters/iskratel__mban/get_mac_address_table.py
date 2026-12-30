# ---------------------------------------------------------------------
# Iskratel.MBAN.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import IskratelMBANProfile


class Script(BaseGetMACAddressTable[IskratelMBANProfile]):
    name = "Iskratel.MBAN.get_mac_address_table"

    rx_line = re.compile(
        r"^(Current MAC addresses\s+:)?\s*(?P<mac>\S+)\s+\-\s+(?P<interface>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cpu_mac = self.scripts.get_chassis_id()[0]["first_chassis_mac"]
        cmd = "show bridge mactable"
        if interface is not None:
            cmd += f" interface {interface}"
        r = []
        for match in self.rx_line.finditer(self.cli(cmd)):
            if match.group("mac") == cpu_mac:
                mtype = "C"
            else:
                mtype = "D"
            r.append(
                {
                    "vlan_id": 1,
                    "mac": match.group("mac"),
                    "interfaces": [match.group("interface")],
                    "type": mtype,
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
