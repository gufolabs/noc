# ---------------------------------------------------------------------
# Huawei.VRP.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import HuaweiVRPProfile


class Script(BaseGetARP[HuaweiVRPProfile]):
    name = "Huawei.VRP.get_arp"

    rx_arp_line_vrp5 = re.compile(
        r"^(?P<ip>(\d+\.){3}\d+)\s+(?P<mac>[0-9a-f\-]+)\s+\d*\s*.{3}\s+(?P<interface>\S+)",
        re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )

    def execute_vrp5(self, vrf=None):
        if self.is_kernelgte_5_3:
            displayarp = "display arp"
        elif vrf:
            displayarp = f"display arp vpn-instance {vrf}"
        else:
            displayarp = "display arp all"
        return self.cli(displayarp, list_re=self.rx_arp_line_vrp5)

    rx_arp_line_vrp3 = re.compile(
        r"^\s*(?P<ip>\d+\.\S+)\s+(?P<mac>[0-9a-f]\S+)"
        r"\s+(?P<vlan>\d+)\s+(?P<interface>\S+)\s+\d+\s+(?P<type>D|S)",
        re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )

    def execute_vrp3(self, vrf=None):
        arp = self.cli("display arp")
        return [
            {
                "ip": match.group("ip"),
                "interface": match.group("interface"),
                "mac": match.group("mac"),
            }
            for match in self.rx_arp_line_vrp3.finditer(arp)
        ]

    def execute_cli(self, vrf=None, **kwargs: Any) -> list[GetARPItem] | None:
        if self.is_kernel_3:
            return self.execute_vrp3(vrf)
        if self.is_kernelgte_5:
            return self.execute_vrp5(vrf)
