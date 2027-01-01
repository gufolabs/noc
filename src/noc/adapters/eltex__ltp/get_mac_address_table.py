# ---------------------------------------------------------------------
# Eltex.LTP.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.text import parse_table

from .profile import EltexLTPProfile


class Script(BaseGetMACAddressTable[EltexLTPProfile]):
    name = "Eltex.LTP.get_mac_address_table"

    rx_gpon = re.compile(
        r"^\s*\d+\s+\S+\s+\d+\s+(?P<interfaces>\d+)\s+\d+\s+"
        r"(?P<vlan_id>\d+)\s+(\d+\s+)?\s+\d+\s+(?P<mac>\S+:\S+)\s*\n",
        re.MULTILINE,
    )

    rx_switch = re.compile(
        r"^(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s+(?P<interfaces>(\S+ \d+|\S+))\s+"
        r"(?P<type>\S+)\s+\S+\s+\S+\s+\d+\s*$",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []

        # Switch ports
        cmd = "show mac"
        if vlan is not None:
            cmd += f" include vlan {vlan}"
        elif interface is not None:
            cmd += f" include interface {interface}"
        elif mac is not None:
            cmd += f" include mac {self.profile.convert_mac(mac)}"
        with self.profile.switch(self):
            t = parse_table(self.cli(cmd))
            for i in t:
                # 0      00:00:00:00:00:00   (invalid port 00:20:00)
                if i[1] == "00:00:00:00:00:00":
                    continue
                if i[3] == "Dynamic":
                    mtype = "D"
                else:
                    mtype = "S"
                r.append({"vlan_id": int(i[0]), "mac": i[1], "interfaces": [i[2]], "type": mtype})

        # GPON ports
        cmd = "show mac interface gpon-port "
        if interface is not None:
            cmd += f" {interface}"
        else:
            cmd += " 0-7"
        for match in self.rx_gpon.finditer(self.cli(cmd)):
            interfaces = match.group("interfaces")
            # 0      00:00:00:00:00:00   (invalid port 00:20:00)
            if match.group("mac") == "00:00:00:00:00:00":
                continue
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [interfaces],
                    "type": "D",
                }
            )

        return cast("list[GetMACAddressTableItem]", r)
