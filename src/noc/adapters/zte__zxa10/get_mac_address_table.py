# ---------------------------------------------------------------------
# ZTE.ZXA10.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.mac import MAC

from .profile import ZTEZXA10Profile


class Script(BaseGetMACAddressTable[ZTEZXA10Profile]):
    name = "ZTE.ZXA10.get_mac_address_table"

    rx_mac = re.compile(
        r"^(?P<mac>\S+[0-9a-f\.]+)\s+(?P<vlan_id>\d+).*(?P<type>Dynamic)\s+(?P<interface>\S+)",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show mac"
        # if interface is not None:
        #    cmd += " interface %s" % interface
        if vlan is not None:
            cmd += f" vlan {vlan}"
        if mac is not None:
            cmd += f" {MAC(mac).to_cisco()}"
        r = []
        for match in self.rx_mac.finditer(self.cli(cmd)):
            if match.group("type") == "N/A":
                continue
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("interface")],
                    "type": {"Dynamic": "D", "Static": "S"}[match.group("type")],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
