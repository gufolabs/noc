# ---------------------------------------------------------------------
# HP.Comware.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import HPComwareProfile


class Script(BaseGetMACAddressTable[HPComwareProfile]):
    name = "HP.Comware.get_mac_address_table"

    rx_line = re.compile(
        r"^(?P<mac>\S{4}-\S{4}-\S{4})\s+(?P<vlan_id>\d+)\s+(?P<if_type>\S+)"
        r"\s+(?P<interface>\S+)\s+\S+",
        re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "display mac-address"
        if mac is not None:
            cmd += f" {self.profile.convert_mac(mac)}"
        if interface is not None:
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        try:
            macs = self.cli(cmd)
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        r = []
        for ll in macs.splitlines():
            match = self.rx_line.match(ll.strip())
            if not match:
                continue
            if match.group("if_type") == "Learned":
                if_type = "D"
            else:
                if_type = "S"
            r.append(
                {
                    "vlan_id": match.group("vlan_id"),
                    "mac": match.group("mac"),
                    "interfaces": [match.group("interface")],
                    "type": if_type,
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
