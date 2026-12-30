# ---------------------------------------------------------------------
# Huawei.VRP3.get_mac_address_table
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import HuaweiVRP3Profile


class Script(BaseGetMACAddressTable[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.get_mac_address_table"
    rx_line = re.compile(
        r"^\s*(?:\d+)\s+(?:\d+)\s+(?:\d+)\s+(?P<vlan_id>\d+)\s+(?P<interfaces>\d+/\d+)\s+(?P<mac>\S+)",
        re.MULTILINE,
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs
    ) -> list[GetMACAddressTableItem]:
        with self.configure():
            self.cli("interface lan 0/0")
            cmd = "show mac-table"
            reset = ""
            if mac is not None:
                reset += f" address {self.profile.convert_mac(mac)}"
            if interface is not None:
                reset += f" port {interface}"
            if vlan is not None:
                reset += f" vlan {vlan}"
            if not reset:
                reset = " all"
            cmd = cmd + reset
            try:
                macs = self.cli(cmd)
            except self.CLISyntaxError as e:
                # Not supported at all
                raise NotImplementedError from e
            return cast(
                "list[GetMACAddressTableItem]",
                [
                    {
                        "vlan_id": match.group("vlan_id"),
                        "mac": match.group("mac"),
                        "interfaces": [match.group("interfaces")],
                        "type": "D",
                    }
                    for match in self.rx_line.finditer(macs)
                ],
            )
