# ---------------------------------------------------------------------
# Nateks.FlexGain.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import NateksFlexGainProfile


class Script(BaseGetMACAddressTable[NateksFlexGainProfile]):
    name = "Nateks.FlexGain.get_mac_address_table"

    rx_line = re.compile(
        r"^\d+\s+(?P<interface>\S+)\s+v(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s+(?P<type>\S+)",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show fdb"
        if interface is not None:
            cmd += f" grep {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        if mac is not None:
            cmd += f" grep {mac}"
        macs = self.cli(cmd)
        return cast(
            "list[GetMACAddressTableItem]",
            [
                {
                    "vlan_id": int(match.group("vlan_id")),
                    "mac": mac or match.group("mac"),
                    "interfaces": [match.group("interface")],
                    "type": {"DYNAMIC": "D", "STATIC": "S"}[match.group("type")],
                }
                for match in self.rx_line.finditer(macs)
            ],
        )
