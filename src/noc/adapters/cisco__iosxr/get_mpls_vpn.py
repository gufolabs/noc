# ---------------------------------------------------------------------
# Cisco.IOSXR.get_mpls_vpn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mpls_vpn import BaseGetMPLSVPN, GetMPLSVPNItem

from .profile import CiscoIOSXRProfile


class Script(BaseGetMPLSVPN[CiscoIOSXRProfile]):
    name = "Cisco.IOSXR.get_mpls_vpn"

    rx_vrf = re.compile(r"^VRF\s+(?P<name>[^;]+);\s+RD\s+(?P<rd>[^;]+);.+$")

    def is_not_set(self, s):
        if isinstance(s, str):
            return s.strip().lower() == "not set"
        return False

    def execute(self, **kwargs) -> list[GetMPLSVPNItem]:
        vpns = []
        v = self.cli("show vrf all detail")
        current = None
        in_interfaces = False
        for l in v.splitlines():
            # Look for new VRF
            match = self.rx_vrf.match(l)
            if match:
                if current:
                    # Write existing VRF
                    vpns.append(current)
                # Create new VRF
                current: dict[str, Any] = {
                    "name": match.group("name"),
                    "type": "VRF",
                    "status": True,
                    "interfaces": [],
                }
                # Add RD when exists
                rd = match.group("rd")
                if not self.is_not_set(rd):
                    current["rd"] = rd
                in_interfaces = False
                continue
            if not current:
                continue
            # Look for description
            if l.startswith("Description "):
                description = l[12:].strip()
                if not self.is_not_set(description):
                    current["description"] = description
                continue
            # Look for interfaces
            if l.startswith("Interfaces:"):
                in_interfaces = True
                continue
            if in_interfaces:
                if l.startswith(" "):
                    current["interfaces"].append(l.strip())
                else:
                    in_interfaces = False
        if current:
            vpns.append(current)
        return cast("list[GetMPLSVPNItem]", vpns)
