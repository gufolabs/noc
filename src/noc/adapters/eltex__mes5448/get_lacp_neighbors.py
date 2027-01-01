# ---------------------------------------------------------------------
# Eltex.MES5448.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lacp_neighbors import (
    BaseGetLACPNeighbors,
    GetLACPNeighbors,
    GetLACPNeighborsBundle,
)
from noc.core.text import parse_table

from .profile import EltexMES5448Profile


class Script(BaseGetLACPNeighbors[EltexMES5448Profile]):
    name = "Eltex.MES5448.get_lacp_neighbors"

    def execute(self, **kwargs: Any) -> list[GetLACPNeighbors]:
        p = self.scripts.get_portchannel()
        if not p:
            return []
        mac = self.scripts.get_chassis_id()[0]["first_chassis_mac"]
        r: list[GetLACPNeighbors] = []
        for i in parse_table(self.cli("show lacp partner all")):
            if i[2] == "00:00:00:00:00:00":
                continue
            _s1, _s2, s3 = i[0].split("/")
            bundle = {
                "interface": i[0],
                "local_port_id": s3,
                "remote_system_id": i[2],
                "remote_port_id": int(i[5]),
            }
            found = False
            for iface in r:
                if iface["lag_id"] == i[3]:
                    iface["bundle"].append(cast("GetLACPNeighborsBundle", bundle))
                    found = True
                    break
            if not found:
                for iface in p:
                    for member in iface["members"]:
                        if member == i[0]:
                            r.append(
                                cast(
                                    "GetLACPNeighbors",
                                    {
                                        "lag_id": i[3],  # XXX check this
                                        "interface": iface["interface"],
                                        "system_id": mac,
                                        "bundle": [bundle],
                                    },
                                )
                            )
                            found = True
                            break
                    if found:
                        break
        return r
