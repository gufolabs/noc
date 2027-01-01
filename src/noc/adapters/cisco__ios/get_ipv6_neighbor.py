# ---------------------------------------------------------------------
# Cisco.IOS.get_ipv6_neighbor
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_ipv6_neighbor import (
    BaseGetIPv6Neighbor,
    GetIPv6NeighborItem,
    NeighborState,
)

from .profile import CiscoIOSProfile


class Script(BaseGetIPv6Neighbor[CiscoIOSProfile]):
    name = "Cisco.IOS.get_ipv6_neighbor"

    rx_line = re.compile(
        r"^(?P<ip>[0-9a-fA-F:\.]+)\s+"
        r"\d+\s+"
        r"(?P<mac>[0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4})\s+"
        r"(?P<state>\S+)\s+"
        r"(?P<interface>\S+)\s*$"
    )

    s_map = {
        "INCMP": "incomplete",
        "REACH": "reachable",
        "STALE": "stale",
        "DELAY": "delay",
        "PROBE": "probe",
    }

    def execute_cli(self, vrf=None, **kwargs) -> list[GetIPv6NeighborItem]:
        # Get states
        cmd = "show ipv6 neighbor"
        r = cast("list[GetIPv6NeighborItem]", self.cli(cmd, list_re=self.rx_line))
        # Remap states
        for n in r:
            n["state"] = NeighborState(self.s_map[n["state"]])
        return r
