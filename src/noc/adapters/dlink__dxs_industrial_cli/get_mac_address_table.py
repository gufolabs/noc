# ---------------------------------------------------------------------
# DLink.DxS_Industrial_CLI.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.text import parse_table

from .profile import DLinkDxSIndustrialCLIProfile


class Script(BaseGetMACAddressTable[DLinkDxSIndustrialCLIProfile]):
    name = "DLink.DxS_Industrial_CLI.get_mac_address_table"

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show mac-address-table"
        if mac is not None:
            cmd += f" address {self.profile.convert_mac(mac)}"
        if interface is not None:
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        v = self.cli(cmd)
        r = []
        t = parse_table(v)
        for i in t:
            if i[3] == "CPU":
                continue
            r.append(
                {
                    "vlan_id": i[0],
                    "mac": i[1],
                    "interfaces": [i[3]],
                    "type": {"dynamic": "D", "static": "S"}[i[2].lower()],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
