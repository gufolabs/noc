# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC Modules
# NOC modules

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import MikroTikRouterOSProfile


class Script(BaseGetMACAddressTable[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_mac_address_table"
    always_prefer = "S"

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "/interface ethernet switch host print detail without-paging where dynamic"
        out = []
        if mac is not None:
            cmd += f" mac-address={mac}"
        if interface is not None:
            cmd += f" ports={interface}"
        if vlan is not None:
            cmd += f" vlan-id={int(vlan)}"
        try:
            v = self.cli_detail(cmd)
        except self.CLISyntaxError:
            return []
        for n, f, r in v:
            if "vlan-id" not in r:
                break
            if r["vlan-id"] == "0":
                continue
            out.append(
                {
                    "vlan_id": r["vlan-id"],
                    "mac": r["mac-address"],
                    "interfaces": [r["ports"]],
                    "type": "D",
                }
            )

        return cast("list[GetMACAddressTableItem]", out)
