# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_cdp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_cdp_neighbors import BaseGetCDPNeighbors, GetCDPNeighbors

from .profile import MikroTikRouterOSProfile


class Script(BaseGetCDPNeighbors[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_cdp_neighbors"

    def execute(self, **kwargs: Any) -> GetCDPNeighbors:
        device_id = self.scripts.get_fqdn()
        interfaces = []
        for n, f, r in self.cli_detail('/interface print detail without-paging where type="ether"'):
            interfaces.append(r["name"])
        # Get neighbors
        neighbors = []
        for n, f, r in self.cli_detail("/ip neighbor print detail without-paging"):
            if r.get("platform") is None:  # Found in ROS 6.40.9
                return {"device_id": device_id, "neighbors": []}
            platform = r["platform"]
            if platform == "MikroTik":
                continue
            if r["interface"] not in interfaces:
                continue
            if r.get("interface-name") is None or r.get("address") is None:
                continue
            neighbors.append(
                {
                    "device_id": r["identity"],
                    "local_interface": r["interface"],
                    "remote_interface": r["interface-name"],
                    "remote_ip": r["address"],
                    "platform": platform,
                }
            )
        return cast("GetCDPNeighbors", {"device_id": device_id, "neighbors": neighbors})
