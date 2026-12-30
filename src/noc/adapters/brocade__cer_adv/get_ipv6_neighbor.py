# ---------------------------------------------------------------------
# Brocade.CER-ADV.get_ipv6_neighbor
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

from .profile import BrocadeCERADVProfile


class Script(BaseGetIPv6Neighbor[BrocadeCERADVProfile]):
    name = "Brocade.CER-ADV.get_ipv6_neighbor"
    rx_line = re.compile(
        "^(?P<index>\\d+)\\s+(?P<ip>[0-9a-fA-F:\\.]+)\\s+\\d+\\s+(?P<mac>[0-9a-f]{4}\\.[0-9a-f]{4}\\.[0-9a-f]{4})\\s+"
        "(?P<state>\\S+)\\s+(?P<age>\\d+)\\s+(?P<interface>\\S+).*$"
    )
    s_map = {
        "INCOMP": "incomplete",
        "REACH": "reachable",
        "STALE": "stale",
        "DELAY": "delay",
        "PROBE": "probe",
    }

    def execute(self, vrf=None, **kwargs: Any) -> list[GetIPv6NeighborItem]:
        cmd = "show ipv6 neighbor"
        r = cast("list[GetIPv6NeighborItem]", self.cli(cmd, list_re=self.rx_line))
        for n in r:
            n["state"] = NeighborState(self.s_map[n["state"]])

        return r
