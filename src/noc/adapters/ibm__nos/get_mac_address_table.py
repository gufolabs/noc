# ---------------------------------------------------------------------
# IBM.NOS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import IBMNOSProfile


class Script(BaseGetMACAddressTable[IBMNOSProfile]):
    name = "IBM.NOS.get_mac_address_table"

    rx_mac = re.compile(
        r"^\s+(?P<mac>\S+)\s+(?P<vlan_id>\d+)\s+(?P<port>\S+)\s+(?P<state>\S+)\s*$", re.MULTILINE
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show mac-address-table"
        if mac is not None:
            cmd += f" address {self.profile.convert_mac(mac)}"
        if interface is not None:
            cmd += f" interface port {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        try:
            v = self.cli(cmd)
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        return cast(
            "list[GetMACAddressTableItem]",
            [
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("port")],
                    "type": "D",
                }
                for match in self.rx_mac.finditer(v)
            ],
        )
