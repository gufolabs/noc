# ---------------------------------------------------------------------
# Cisco.IOS.get_rep_topology
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_rep_topology import BaseGetREPTopology, GetREPTopology

from .profile import CiscoIOSProfile


class Script(BaseGetREPTopology[CiscoIOSProfile]):
    name = "Cisco.IOS.get_rep_topology"
    rx_port = re.compile(
        r"^(?P<host>\S+), (?P<port>\S+)\s+\((?P<role>[^)]+)\)\n"
        r"\s+(?P<state>Open|Alternate|Failed) Port,.+?\n"
        r"\s+Bridge MAC: (?P<mac>\S+)\n"
        r"\s+.+?\n"
        r"\s+.+?\n"
        r"\s+Neighbor Number:\s+(?P<fwd>\d+)\s*/\s*\[-(?P<rev>\d+)\]",
        re.MULTILINE,
    )

    s_map = {"open": "OPEN", "alternate": "ALT", "failed": "FAIL"}

    def execute(self, **kwargs: Any) -> list[GetREPTopology]:
        try:
            s = self.cli("show rep topology detail")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        r = []
        if not s.strip():
            return cast("list[GetREPTopology]", r)
        for rs in s.split("REP Segment "):
            if not rs:
                continue
            # Fetch segment number
            sn, ports = rs.split("\n", 1)
            rs = {"segment": int(sn), "topology": []}
            # Parse ports
            for match in self.rx_port.finditer(ports):
                role = match.group("role").lower()
                if "primary" in role:
                    edge = "PRI"
                elif "secondary" in role:
                    edge = "SEC"
                else:
                    edge = None
                no_neighbor = "no-neighbor" in role
                rs["topology"].append(
                    {
                        "name": match.group("host"),
                        "mac": match.group("mac"),
                        "port": match.group("port"),
                        "role": self.s_map[match.group("state").lower()],
                        "edge_no_neighbor": no_neighbor,
                        "neighbor_number": int(match.group("fwd")),
                        "rev_neighbor_number": int(match.group("rev")),
                    }
                )
                if edge:
                    rs["topology"][-1]["edge"] = edge
            r.append(rs)
        return cast("list[GetREPTopology]", r)
