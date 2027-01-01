# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_ipv6_neighbor
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_ipv6_neighbor import BaseGetIPv6Neighbor, GetIPv6NeighborItem

from .profile import MikroTikRouterOSProfile


class Script(BaseGetIPv6Neighbor[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_ipv6_neighbor"

    s_map = {
        "noarp": "incomplete",
        "incomplete": "incomplete",
        "reachable": "reachable",
        "stale": "stale",
        "delay": "delay",
        "probe": "probe",
    }

    def execute(self, vrf=None, **kwargs: Any) -> list[GetIPv6NeighborItem]:
        try:
            v = self.cli_detail("/ipv6 neighbor print detail without-paging")
        except self.CLISyntaxError:
            return []
        nb = []
        for n, f, r in v:
            if not r.get("status") or r["status"] == "failed":
                continue
            if r.get("mac-address"):
                nb.append(
                    {
                        "ip": r["address"],
                        "mac": r["mac-address"],
                        "interface": r["interface"],
                        "state": self.s_map[r["status"]],
                    }
                )
            else:
                nb.append(
                    {
                        "ip": r["address"],
                        "interface": r["interface"],
                        "state": self.s_map[r["status"]],
                    }
                )
        return cast("list[GetIPv6NeighborItem]", nb)
