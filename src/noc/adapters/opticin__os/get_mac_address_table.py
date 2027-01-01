# ---------------------------------------------------------------------
# Opticin.OS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import (
    BaseGetMACAddressTable,
    GetMACAddressTableItem,
    MACAddressParameter,
)

from .profile import OpticinOSProfile


class Script(BaseGetMACAddressTable[OpticinOSProfile]):
    name = "Opticin.OS.get_mac_address_table"

    rx_macs = re.compile(
        r"^(?P<mac>\S+)\s+(?P<type>\S+)$", re.MULTILINE | re.IGNORECASE | re.DOTALL
    )

    types = {
        "learned": "D",
        "permanent": "S",
        "dynamic": "D",
        "static": "S",
        "learn": "D",
        "cpu": "S",
    }

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "sh port mac-learning"
        if interface is not None:
            cmd += f" {int(interface.replace('Port', ''))}"
            macs = self.cli(cmd)
            r = []
            for l in macs.splitlines():
                match = self.rx_macs.match(l)
                if match:
                    mac = MACAddressParameter().clean(match.group("mac"))
                    type = match.group("type")
                    vlan = "1"
                    intf = [interface]
                    r.append(
                        {
                            "vlan_id": vlan,
                            "mac": mac,
                            "interfaces": intf,
                            "type": self.types[type.lower()],
                        }
                    )
            return cast("list[GetMACAddressTableItem]", r)
        r = []
        for i in self.scripts.get_interface_status():
            if not bool(i["status"]):
                continue
            cmd = "sh port mac-learning"
            port = i["interface"]
            cmd += f" {int(port.replace('Port', ''))}"
            macs = self.cli(cmd)
            for l in macs.splitlines():
                match = self.rx_macs.match(l)
                if match:
                    mac = MACAddressParameter().clean(match.group("mac"))
                    type = match.group("type")
                    vlan = "1"
                    intf = [port]
                    r.append(
                        {
                            "vlan_id": vlan,
                            "mac": mac,
                            "interfaces": intf,
                            "type": self.types[type.lower()],
                        }
                    )
        return cast("list[GetMACAddressTableItem]", r)
