# ---------------------------------------------------------------------
# Iskratel.ESCOM.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import IskratelESCOMProfile


class Script(BaseGetMACAddressTable[IskratelESCOMProfile]):
    name = "Iskratel.ESCOM.get_mac_address_table"

    rx_line = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s+(?P<iface>\S+)\s+(?P<type>\S+)", re.MULTILINE
    )
    rx_escom_l_line = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s+(?P<type>\S+)\s+(?P<iface>\S+)", re.MULTILINE
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        cmd = "show mac address-table"
        if mac is not None:
            cmd += f"address {mac}"
        if interface is not None:
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        re_find = self.rx_line
        if self.is_escom_l:
            re_find = self.rx_escom_l_line
        for match in re_find.finditer(self.cli(cmd)):
            if match.group("iface") == "0":
                # self mac
                continue
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("iface")],
                    "type": {"dynamic": "D", "static": "S", "self": "C", "secure": "S"}[
                        match.group("type").lower()
                    ],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
