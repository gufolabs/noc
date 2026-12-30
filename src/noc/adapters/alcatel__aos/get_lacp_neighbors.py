# ----------------------------------------------------------------------
# Alcatel.AOS.get_lacp_neighbors
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lacp_neighbors import BaseGetLACPNeighbors, GetLACPNeighbors

from .profile import AlcatelAOSProfile


class Script(BaseGetLACPNeighbors[AlcatelAOSProfile]):
    name = "Alcatel.AOS.get_lacp_neighbors"

    def execute(self, **kwargs: Any) -> list[GetLACPNeighbors]:
        r = []
        d = {}
        for lag in self.scripts.get_portchannel():
            bundle = []
            for port in lag["members"]:
                try:
                    v = self.cli(f"show linkagg port {port}")
                except self.CLISyntaxError as e:
                    raise self.NotSupportedError from e
                d = {
                    l.split(":", 1)[0].strip(): l.split(":", 1)[1].strip()
                    for l in v.splitlines()
                    if ":" in l
                }
                bundle.append(
                    {
                        "interface": port,
                        "local_port_id": int(d["Actor Port"].strip(",")) + 1024,
                        "remote_system_id": d["Partner Oper System Id"].strip(",[]"),
                        "remote_port_id": d["Partner Oper Port"].strip(","),
                    }
                )
            if not lag["members"]:
                return []
            r.append(
                {
                    "lag_id": lag["interface"],
                    "interface": "Ag " + lag["interface"],
                    "system_id": d["Actor System Id"].strip(",[]"),
                    "bundle": bundle,
                }
            )
        return cast("list[GetLACPNeighbors]", r)
