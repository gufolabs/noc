# ---------------------------------------------------------------------
# Vitesse.VSC.get_ipv6_neighbor
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_ipv6_neighbor import (
    BaseGetIPv6Neighbor,
    GetIPv6NeighborItem,
    NeighborState,
)

from .profile import VitesseVSCProfile


class Script(BaseGetIPv6Neighbor[VitesseVSCProfile]):
    name = "Vitesse.VSC.get_ipv6_neighbor"

    rx_line = re.compile(
        r"^(?P<ip>[0-9a-fA-F:\.]+) via (?P<interface>\S+):\s+(?P<mac>\S+)\s+(?P<state>\S+)\s*$"
    )

    s_map = {
        "INCMP": "incomplete",
        "Permanent/REACHABLE": "reachable",
        "STALE": "stale",
        "DELAY": "delay",
        "PROBE": "probe",
    }

    def execute(self, vrf=None, **kwargs: Any) -> list[GetIPv6NeighborItem]:
        # Get states
        cmd = "show ipv6 neighbor"
        r = cast("list[GetIPv6NeighborItem]", self.cli(cmd, list_re=self.rx_line))
        # Remap states
        for n in r:
            n["state"] = NeighborState(self.s_map[n["state"]])
        return r
