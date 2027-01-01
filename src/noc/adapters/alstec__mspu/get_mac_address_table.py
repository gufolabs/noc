# ---------------------------------------------------------------------
# Alstec.MSPU.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import AlstecMSPUProfile


class Script(BaseGetMACAddressTable[AlstecMSPUProfile]):
    name = "Alstec.MSPU.get_mac_address_table"
    cache = True

    rx_line = re.compile(
        r"^\s*(?P<port_no>\d+)\s+(?P<mac>\S+)\s+(?P<cpu>yes|no)\s+\d+\.\d+", re.MULTILINE
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        v = self.scripts.get_arp()
        if not v:
            return []
        for i in v:
            if interface is None:
                iface = i["interface"]
            else:
                iface = interface
            break
        cmd = f"context ip router brctl showmacs {iface}"
        r.extend(
            {
                "vlan_id": 1,
                "mac": match.group("mac"),
                "interfaces": [match.group("port_no")],
                "type": {"no": "D", "yes": "C"}[match.group("cpu").lower()],
            }
            for match in self.rx_line.finditer(self.cli(cmd, cached=True))
        )
        return cast("list[GetMACAddressTableItem]", r)
