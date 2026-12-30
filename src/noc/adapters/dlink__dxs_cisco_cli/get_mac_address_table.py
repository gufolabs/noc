# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseGetMACAddressTable[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.get_mac_address_table"
    rx_line = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+(?P<mac>\S+)\s+(?P<type>\S+)\s+"
        r"(?P<interfaces>\S+\s*\d+\/\d+)$",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show mac-address-table"
        if mac is not None:
            cmd += f" address {self.profile.convert_mac(mac)}"
        if interface is not None:
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        try:
            macs = self.cli(cmd)
        except self.CLISyntaxError as e:
            # Not supported at all
            raise self.NotSupportedError from e
        return cast(
            "list[GetMACAddressTableItem]",
            [
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("interfaces")],
                    "type": {"dynamic": "D", "static": "S"}[match.group("type").lower()],
                }
                for match in self.rx_line.finditer(macs)
            ],
        )
