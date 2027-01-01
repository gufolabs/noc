# ---------------------------------------------------------------------
# Zyxel.ZyNOS_EE.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import ZyxelZyNOSEEProfile


class Script(BaseGetMACAddressTable[ZyxelZyNOSEEProfile]):
    name = "Zyxel.ZyNOS_EE.get_mac_address_table"

    rx_line = re.compile(
        r"^\S+\s+(?P<mac>\S+)\s+(?P<vlan_id>\d+)\s+\d+\s+\d+\s+(?P<interfaces>\d+)\s+\d+\s+(?P<type>\d+)"
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        if interface is not None:
            cmd = f"sys sw mac list {interface}"
        elif mac and vlan is not None:
            mac = mac.lower().replace(":", "")
            cmd = f"sys sw mac search {mac} {vlan}"
        else:
            cmd = "sys sw mac list all"

        macs = self.cli(cmd)
        r = []
        if mac is not None:
            mac = mac.replace(":", "").lower()
            for l in macs.split("\n"):
                match = self.rx_line.match(l.strip())
                if match:
                    mac_address = match.group("mac")
                    vlan_id = match.group("vlan_id")
                    if mac_address == mac:
                        r.append(
                            {
                                "vlan_id": vlan_id,
                                "mac": mac_address,
                                "interfaces": [match.group("interfaces")],
                                "type": {"01": "D", "00": "S"}[match.group("type")],
                            }
                        )
        elif vlan is not None:
            for l in macs.split("\n"):
                match = self.rx_line.match(l.strip())
                if match:
                    mac_address = match.group("mac")
                    vlan_id = match.group("vlan_id")
                    vlan_id = str(int(vlan_id))
                    if vlan_id == str(vlan):
                        r.append(
                            {
                                "vlan_id": vlan_id,
                                "mac": mac_address,
                                "interfaces": [match.group("interfaces")],
                                "type": {"01": "D", "00": "S"}[match.group("type")],
                            }
                        )
        else:
            for l in macs.split("\n"):
                match = self.rx_line.match(l.strip())
                if match:
                    mac_address = match.group("mac")
                    vlan_id = match.group("vlan_id")
                    r.append(
                        {
                            "vlan_id": vlan_id,
                            "mac": mac_address,
                            "interfaces": [match.group("interfaces")],
                            "type": {"01": "D", "00": "S"}[match.group("type")],
                        }
                    )

        return cast("list[GetMACAddressTableItem]", r)
