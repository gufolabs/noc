# ---------------------------------------------------------------------
# Cisco.NXOS.get_mpls_vpn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_mpls_vpn import BaseGetMPLSVPN, GetMPLSVPNItem

from .profile import CiscoNXOSProfile


class Script(BaseGetMPLSVPN[CiscoNXOSProfile]):
    name = "Cisco.NXOS.get_mpls_vpn"

    rx_line_split = re.compile(r"^VRF-Name:\s+", re.MULTILINE)
    rx_line_name = re.compile(
        r"^(?P<name>\S+),\s+VRF-ID:\s(?P<id>\d+),\s+State:\s+(?P<state>Up|Down)\s+",
        re.MULTILINE,
    )
    rx_line_rd = re.compile(r"^\s+RD:\s(?P<rd>\d\S*:\d)\s*", re.MULTILINE)

    def execute(self, **kwargs) -> list[GetMPLSVPNItem]:
        t = self.cli("show vrf interface")
        vrfif = {}
        firstline = True
        for ll in t.splitlines():
            if firstline:
                firstline = False
                continue
            ll = ll.strip().split()
            if ll[1] not in vrfif:
                vrfif[ll[1]] = []
            vrfif[ll[1]].append(ll[0])
        vpns = []

        v = self.cli("show vrf detail")
        for I in self.rx_line_split.split(v)[1:]:
            match = self.ensure_search(self.rx_line_name, I)
            name = match.group("name")
            match = self.ensure_search(self.rx_line_rd, I)
            rd = match.group("rd")

            vpn = {
                "type": "VRF",
                "status": True,
                "name": name,
                "interfaces": vrfif.get(name, []),
                "rd": rd,
            }
            vpns.append(vpn)

        return cast("list[GetMPLSVPNItem]", vpns)
