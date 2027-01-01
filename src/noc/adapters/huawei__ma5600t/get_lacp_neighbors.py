# ---------------------------------------------------------------------
# Huawei.MA5600T.get_lacp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_lacp_neighbors import BaseGetLACPNeighbors, GetLACPNeighbors

from .profile import HuaweiMA5600TProfile


class Script(BaseGetLACPNeighbors[HuaweiMA5600TProfile]):
    name = "Huawei.MA5600T.get_lacp_neighbors"

    rx_bundle = re.compile(
        r"^\s+Port Number\s+: (?P<local_port_id>\S+)\s*\n"
        r"^\s+Selected AggID : \d+\s*\n"
        r"^\s+System ID\s+: \d+, (?P<system_id>\S+)\s*\n"
        r".+\n"
        r"^Partner\s*\n"
        r"^\s+System ID\s+: \d+, (?P<remote_system_id>\S+)\s*\n"
        r"^\s+Port Number\s+: (?P<remote_port_id>\S+)\s*\n",
        re.MULTILINE | re.DOTALL,
    )

    def execute_cli(self, **kwargs) -> list[GetLACPNeighbors]:
        r = []
        for pc in self.scripts.get_portchannel():
            lacp = {"lag_id": pc["interface"], "interface": pc["interface"], "bundle": []}
            for port in pc["members"]:
                c = self.cli(f"display lacp link-aggregation port {port}")
                match = self.rx_bundle.search(c)
                if not match:
                    continue
                lacp["system_id"] = match.group("system_id")
                lacp["bundle"].append(
                    {
                        "interface": port,
                        "local_port_id": match.group("local_port_id"),
                        "remote_system_id": match.group("remote_system_id"),
                        "remote_port_id": match.group("remote_port_id"),
                    }
                )
            r.append(lacp)
        return cast("list[GetLACPNeighbors]", r)
