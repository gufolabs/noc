# ---------------------------------------------------------------------
# OneAccess.TDRE.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import OneAccessTDREProfile


class Script(BaseGetMACAddressTable[OneAccessTDREProfile]):
    name = "OneAccess.TDRE.get_mac_address_table"

    rx_line = re.compile(
        r"^\s+macAddress = (?P<mac>\S+)\s*\n"
        r"^\s+port = (?P<port>port\d)\s*\n"
        r"^\s+type = (?P<type>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        self.cli("SELGRP Status")
        for etherswitch in ["1", "2"]:
            c = self.cli(f"GET ethernet{etherswitch}/switchCache[]/")
            for match in self.rx_line.finditer(c):
                if match.group("type") == "dynamic":
                    mtype = "D"
                else:
                    mtype = "S"
                mac = match.group("mac")
                found = False
                for m in r:
                    if mac == m["mac"]:
                        found = True
                        break
                if not found:
                    r.append(
                        {
                            "vlan_id": 1,  # XXX Can not get vlan id
                            "mac": match.group("mac"),
                            "interfaces": [match.group("port")],
                            "type": mtype,
                        }
                    )
        return cast("list[GetMACAddressTableItem]", r)
