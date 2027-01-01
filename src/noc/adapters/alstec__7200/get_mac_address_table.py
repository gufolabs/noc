# ---------------------------------------------------------------------
# Alstec.7200.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import Alstec7200Profile


class Script(BaseGetMACAddressTable[Alstec7200Profile]):
    name = "Alstec.7200.get_mac_address_table"

    rx_all = re.compile(
        r"^(?P<vlan_id>\S\S:\S\S):(?P<mac>\S+)\s+(?P<interface>\S+)\s+\d+\s+(?P<type>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_iface = re.compile(r"^(?P<mac>\S+)\s+(?P<vlan_id>\d+)\s+(?P<type>\S+)\s*\n", re.MULTILINE)
    rx_vlan = re.compile(r"^(?P<mac>\S+)\s+(?P<interface>\S+)\s+(?P<type>\S+)\s*\n", re.MULTILINE)

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show mac-addr-table"
        rx_line = self.rx_all
        if interface is not None:
            cmd += f" interface {interface}"
            rx_line = self.rx_iface
        if vlan is not None:
            cmd += f" vlan {vlan}"
            rx_line = self.rx_vlan
        if (mac is not None) and (vlan is not None):
            cmd += f" {mac} {vlan}"
            rx_line = self.rx_all
        r = []
        for match in rx_line.finditer(self.cli(cmd)):
            if match.group("type") == "Learned":
                mtype = "D"
            elif match.group("type") == "Management":
                mtype = "C"
            else:
                mtype = "S"
            if vlan is not None:
                _vlan = vlan
            elif len(match.group("vlan_id")) == 5:
                _vlan = int((match.group("vlan_id")).replace(":", ""), 16)
            else:
                _vlan = int(match.group("vlan_id"))
            if interface is not None:
                _iface = interface
            else:
                _iface = match.group("interface")
            r.append(
                {"vlan_id": _vlan, "mac": match.group("mac"), "interfaces": [_iface], "type": mtype}
            )
        return cast("list[GetMACAddressTableItem]", r)
