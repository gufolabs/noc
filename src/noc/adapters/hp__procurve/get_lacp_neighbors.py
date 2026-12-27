# ---------------------------------------------------------------------
# HP.ProCurve.get_lacp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_lacp_neighbors import BaseGetLACPNeighbors, GetLACPNeighbors
from noc.core.text import parse_table

from .profile import HPProCurveProfile


class Script(BaseGetLACPNeighbors[HPProCurveProfile]):
    name = "HP.ProCurve.get_lacp_neighbors"

    rx_system_id = re.compile(r"System ID\s*:\s*(?P<system_id>\S+)")

    def execute_cli(self, **kwargs) -> list[GetLACPNeighbors]:
        v = self.cli("show lacp")
        p_map = {}
        for r in parse_table(v):
            p_map[r[0]] = {"key": r[-1], "aggregate": r[2]}
        m: dict[str, Any] = {}
        v = self.cli("show lacp peer")
        sid = self.ensure_search(self.rx_system_id, v).group("system_id")
        for r in parse_table(v):
            lag = self.profile.convert_interface_name(r[1])
            if lag not in m:
                m[lag] = {"lag_id": lag[3:], "interface": lag, "system_id": sid, "bundle": []}
            if r[6] != "Active":
                continue
            lport = self.profile.convert_interface_name(r[0])
            m[lag]["bundle"].append(
                {
                    "interface": lport,
                    "local_port_id": r[5],
                    "remote_system_id": r[2],
                    "remote_port_id": r[3],
                }
            )
        return list(m.values())
