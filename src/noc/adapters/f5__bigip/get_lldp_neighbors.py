# ---------------------------------------------------------------------
# f5.BIGIP.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors, GetLLDPNeighbors

from .profile import f5BIGIPProfile


class Script(BaseGetLLDPNeighbors[f5BIGIPProfile]):
    name = "f5.BIGIP.get_lldp_neighbors"

    def execute(self, **kwargs: Any) -> list[GetLLDPNeighbors]:
        r = []
        v = self.cli("show /net lldp-neighbors")
        for h, data in self.parse_blocks(v):
            for row in data.splitlines():
                lp, rc, rp = row.split(None, 2)
                r.append(
                    {
                        "local_interface": lp,
                        "neighbors": [
                            {"remote_chassis_id": rc, "remote_port": rp, "remote_capabilities": 0}
                        ],
                    }
                )
        return cast("list[GetLLDPNeighbors]", r)
