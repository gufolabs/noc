# ---------------------------------------------------------------------
# Extreme.Summit200.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import ExtremeSummit200Profile


class Script(BaseGetMACAddressTable[ExtremeSummit200Profile]):
    name = "Extreme.Summit200.get_mac_address_table"

    rx_line = re.compile(
        r"^\d\S+\s+(?P<mac>\S+)\s+\S+\((?P<vlan_id>\d+)\)\s+\d+\s+\d+\s+"
        r"(?P<type>([dhmis\s]+))\s+(?P<interfaces>\d+)",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show fdb"
        if mac is not None:
            cmd += f" {self.profile.convert_mac(mac)}"
        if interface is not None:
            cmd += f" ports {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        r = []
        v = self.cli(cmd)
        for match in self.rx_line.finditer(v):
            mactype = match.group("type")
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("interfaces")],
                    "type": {
                        "d m": "D",
                        "dhm": "D",
                        "dhmi": "D",
                        "d mi": "D",
                        "s m": "S",
                        "shm": "S",
                    }[mactype.strip()],
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
