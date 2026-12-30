# ---------------------------------------------------------------------
# Brocade.CER-ADV.get_mpls_vpn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_mpls_vpn import BaseGetMPLSVPN, GetMPLSVPNItem

from .profile import BrocadeCERADVProfile


class Script(BaseGetMPLSVPN[BrocadeCERADVProfile]):
    name = "Brocade.CER-ADV.get_mpls_vpn"
    rx_line = re.compile(
        "^(?P<vrf>.+?)\\s+(?P<rd>\\S+:\\S+|<not set>)\\s+[AI]\\s+\\|\\s+[AI]\\s*\\|\\s+[AI]\\s+(?P<iface>.*)$",
        re.IGNORECASE,
    )

    def execute(self, **kwargs) -> list[GetMPLSVPNItem]:
        vpns = []
        v = self.cli("show ip vrf")
        for l in v.splitlines():
            match = self.rx_line.match(l)
            if match:
                iface = match.group("iface").strip()
                if iface:
                    interfaces = iface.split()
                else:
                    interfaces = []
                vpn = {
                    "type": "VRF",
                    "status": True,
                    "name": match.group("vrf"),
                    "interfaces": interfaces,
                }
                rd = match.group("rd")
                if ":" in rd:
                    vpn["rd"] = rd
                vpns.append(vpn)

        return cast("list[GetMPLSVPNItem]", vpns)
