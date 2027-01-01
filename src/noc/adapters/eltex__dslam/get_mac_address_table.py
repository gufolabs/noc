# ---------------------------------------------------------------------
# Eltex.DSLAM.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import EltexDSLAMProfile


class Script(BaseGetMACAddressTable[EltexDSLAMProfile]):
    name = "Eltex.DSLAM.get_mac_address_table"

    rx_mac = re.compile(r"(?P<mac>\S{17}) \[(?P<interface>.{4})\]")

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        try:
            cmd = self.cli("switch show mac table all")
        except self.CLISyntaxError:
            return []
        for match in self.rx_mac.finditer(cmd):
            interface = match.group("interface").strip()
            if interface == "cpu":
                mtype = "C"
            else:
                mtype = "D"
            r.append(
                {"vlan_id": 1, "mac": match.group("mac"), "interfaces": [interface], "type": mtype}
            )
        return cast("list[GetMACAddressTableItem]", r)
