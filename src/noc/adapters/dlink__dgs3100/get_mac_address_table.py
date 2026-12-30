# ---------------------------------------------------------------------
# DLink.DGS3100.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.adapters.dlink__dgs3100.profile import DGS3100
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import DLinkDGS3100Profile


class Script(BaseGetMACAddressTable[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_mac_address_table"

    always_prefer = "S"

    rx_line = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+\S+\s+(?P<mac>\S+)\s+"
        r"(?P<interfaces>\S+)\s+(?P<type>\S+)\s*(\S*\s*)?$",
        re.MULTILINE,
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs
    ) -> list[GetMACAddressTableItem]:
        # Fallback to CLI
        cmd = "show fdb"
        if mac is not None:
            cmd += f" mac_address {mac}"
        if interface is not None:
            cmd += f" port {interface}"
        if vlan is not None:
            if self.match_version(DGS3100, version__gte="3.60.30"):
                cmd += f" vlanid {int(vlan)}"
            else:
                for v in self.scripts.get_vlans():
                    if v["vlan_id"] == vlan:
                        cmd += f" vlan {v['name']}"
                        break
        return cast(
            "list[GetMACAddressTableItem]",
            [
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("interfaces")],
                    "type": {
                        "dynamic": "D",
                        "static": "S",
                        "deleteontimeout": "D",
                        "deleteonreset": "D",
                        "permanent": "S",
                        "self": "S",
                    }[match.group("type").lower()],
                }
                for match in self.rx_line.finditer(self.cli(cmd))
            ],
        )
