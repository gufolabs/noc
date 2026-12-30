# ---------------------------------------------------------------------
# HP.Comware.get_mpls_vpn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mpls_vpn import BaseGetMPLSVPN, GetMPLSVPNItem

from .profile import HPComwareProfile


class Script(BaseGetMPLSVPN[HPComwareProfile]):
    name = "HP.Comware.get_mpls_vpn"

    rx_line = re.compile(r"^\s+(?P<vrf>\S+)\s+(?P<rd>\S+:\S+|<not set>)\s+", re.MULTILINE)
    rx_if = re.compile(r"^\s+Interfaces : (?P<ifaces>.+)", re.MULTILINE | re.DOTALL)

    def execute_cli(self, **kwargs: Any) -> list[GetMPLSVPNItem]:
        vpns = []
        try:
            v = self.cli("display ip vpn-instance")
        except self.CLISyntaxError:
            return []
        for ll in v.splitlines():
            match = self.rx_line.match(ll)
            if match:
                vrf = match.group("vrf")
                v1 = self.cli(f"display ip vpn-instance instance-name {vrf}")
                match1 = self.rx_if.search(v1)
                if match1:
                    interfaces = match1.group("ifaces").replace("\n", "")
                    interfaces = interfaces.replace(" ", "").split(",")
                vpn = {
                    "type": "VRF",
                    "status": True,
                    "name": vrf,
                    "rd": match.group("rd"),
                    "interfaces": interfaces,
                }
                vpns.append(vpn)
        return cast("list[GetMPLSVPNItem]", vpns)
