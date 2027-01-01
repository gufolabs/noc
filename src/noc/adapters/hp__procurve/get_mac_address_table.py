# ---------------------------------------------------------------------
# HP.ProCurve.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
# NOC Modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import HPProCurveProfile


class Script(BaseGetMACAddressTable[HPProCurveProfile]):
    name = "HP.ProCurve.get_mac_address_table"

    rx_fdb_vlan = re.compile(r"dot1qVlanFdbId\.\d+\.(\d+)\s*=\s*(\d+)")
    rx_line = re.compile(r"dot1qTpFdbPort\.(\d+)\.(\S+)\s*=\s*(\d+)")
    rx_if = re.compile(r"ifName\.(\d+)\s*=\s*(\S+)")

    def execute_cli(self, **kwargs) -> list[GetMACAddressTableItem]:
        if self.is_old_cli:
            msg = "Old CLI with SNMP only access"
            raise NotImplementedError(msg)
        r = []
        v = self.cli("display mac-address")
        for row in v.split("\n\n")[0].splitlines()[1:]:
            if not row.strip():
                continue
            mac, vlan_id, _state, port, _ = row.split(maxsplit=4)
            if mac == "000000-000008":
                continue
            port = self.profile.convert_interface_name(port)
            r.append({"vlan_id": vlan_id, "mac": mac, "interfaces": [port], "type": "D"})
        return cast("list[GetMACAddressTableItem]", r)
