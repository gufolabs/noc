# ---------------------------------------------------------------------
# Ericsson.MINI_LINK.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem
from noc.core.text import parse_table
from noc.core.validators import is_int

from .profile import EricssonSEOSProfile


class Script(BaseGetMACAddressTable[EricssonSEOSProfile]):
    name = "Ericsson.SEOS.get_mac_address_table"

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = self.cli("show mac-address-table")
        # if mac is not None:
        #    cmd += " address %s" % mac
        if interface is not None:
            cmd += f" port {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        r = []
        t = parse_table(cmd, footer="^show mac-address-table")
        r.extend(
            {
                "vlan_id": i[0],
                "mac": i[1],
                "interfaces": [self.profile.convert_interface_name(i[4])],
                "type": "D" if i[2] == "learned" else "S",
            }
            for i in t
            if is_int(i[0])
        )
        return cast("list[GetMACAddressTableItem]", r)
