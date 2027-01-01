# ---------------------------------------------------------------------
# HP.Aruba.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import HPArubaProfile


class Script(BaseGetARP[HPArubaProfile]):
    name = "HP.Aruba.get_arp"
    rx_arp_table = re.compile(
        r"(?P<address>\d+\.\d+\.\d+\.\d+)\s+(?P<mac>\S+)\s+"
        r"(?P<port>\S+)\s+(?P<pprot>\d+/\d+/\d+|lag\d+)"
    )

    def execute_cli(self, **kwargs) -> list[GetARPItem]:
        r = []
        v = self.cli("show arp")
        for ip, mac, vlan, port in self.rx_arp_table.findall(v):
            r.append(
                {
                    "ip": ip,
                    "mac": mac,
                    "interface": port,
                }
            )
        return cast("list[GetARPItem]", r)
