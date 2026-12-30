# ---------------------------------------------------------------------
# AlliedTelesis.AT9900.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import AlliedTelesisAT9900Profile


class Script(BaseGetMACAddressTable[AlliedTelesisAT9900Profile]):
    name = "AlliedTelesis.AT9900.get_mac_address_table"
    rx_line = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s*(?P<mac>\S+)\s*(?P<interfaces>\S+)\s*"
        r"(?P<type>\S+)\s*(?P<test>\d+)",
        re.IGNORECASE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show switch fdb"
        if mac is not None:
            cmd += f" address={mac}"
        if interface is not None:
            cmd += f" port={interface}"
        if vlan is not None:
            cmd += f" vlan={vlan}"
        vlans = self.cli(cmd)
        vlans = self.strip_first_lines(vlans, 6)
        r = []
        for l in vlans.split("\n"):
            match = self.rx_line.match(l.strip())
            if match:
                r.append(
                    {
                        "vlan_id": match.group("vlan_id"),
                        "mac": match.group("mac"),
                        "interfaces": [match.group("interfaces")],
                        "type": {"dynamic": "D", "static": "S"}[match.group("type")],
                    }
                )
        return cast("list[GetMACAddressTableItem]", r)
