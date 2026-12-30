# ---------------------------------------------------------------------
# Supertel.K2X.get_ipv6_neighbor
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_ipv6_neighbor import BaseGetIPv6Neighbor, GetIPv6NeighborItem

from .profile import SupertelK2XProfile


class Script(BaseGetIPv6Neighbor[SupertelK2XProfile]):
    name = "Supertel.K2X.get_ipv6_neighbor"

    rx_line = re.compile(
        r"\s*(?P<interface>\S+)\s+"
        r"(?P<ip>[0-9a-fA-F:\.]+)\s+"
        r"(?P<mac>[0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4})\s+"
        r"(?P<state>\S+)\s*$"
    )

    s_map = {
        "INCMP": "incomplete",
        "REACH": "reachable",
        "STALE": "stale",
        "DELAY": "delay",
        "PROBE": "probe",
    }

    def execute(self, vrf=None, **kwargs: Any) -> list[GetIPv6NeighborItem]:
        # Get states
        r = []
        for cmd in ["show ipv6 neighbors static", "show ipv6 neighbors dynamic"]:
            r += self.cli(cmd, list_re=self.rx_line)
        # Remap states
        #        for n in r:
        #            n["state"] = NeighborState(self.s_map[n["state"]])
        return r
