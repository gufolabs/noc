# ---------------------------------------------------------------------
# Extreme.XOS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import ExtremeXOSProfile


class Script(BaseGetMACAddressTable[ExtremeXOSProfile]):
    name = "Extreme.XOS.get_mac_address_table"
    TIMEOUT = 1900

    rx_line = re.compile(
        r"^(?P<mac>\S+)\s+\S+\((?P<vlan_id>\d+)\)\s+\d+\s+"
        r"(?P<type>([dhmis\s]+))\s+?(?:\S+)?\s+"
        r"(?P<interfaces>\d+(\:\d+)?)(?:\S+)?$"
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
        vlans = self.cli(cmd)
        r = []
        for l in vlans.split("\n"):
            match = self.rx_line.match(l.strip())
            if match:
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
