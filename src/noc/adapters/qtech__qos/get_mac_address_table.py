# ---------------------------------------------------------------------
# Qtech.QOS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import QtechQOSProfile


class Script(BaseGetMACAddressTable[QtechQOSProfile]):
    name = "Qtech.QOS.get_mac_address_table"

    rx_line = re.compile(
        r"^(?P<mac>\S+)\s+(?P<iface>P\d+)\s+(?P<vlan_id>\d+)\s+(?P<type>\S+)", re.MULTILINE
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        cmd = "show mac-address-table l2-address"
        # if mac is not None:
        #    cmd += "address %s" % mac
        if interface is not None:
            cmd += f" port {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        r.extend(
            {
                "vlan_id": match.group("vlan_id"),
                "mac": match.group("mac"),
                "interfaces": [match.group("iface")],
                "type": {"dynamic": "D"}[match.group("type").lower()],
            }
            for match in self.rx_line.finditer(self.cli(cmd))
        )
        return cast("list[GetMACAddressTableItem]", r)
