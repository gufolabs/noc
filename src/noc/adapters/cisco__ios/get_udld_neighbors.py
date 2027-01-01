# ---------------------------------------------------------------------
# Cisco.IOS.get_udld_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_udld_neighbors import BaseGetUDLDNeighbors, GetUDLDNeighbors

from .profile import CiscoIOSProfile


class Script(BaseGetUDLDNeighbors[CiscoIOSProfile]):
    name = "Cisco.IOS.get_udld_neighbors"

    rx_split = re.compile(r"^Interface\s+", re.MULTILINE | re.IGNORECASE)
    rx_entry = re.compile(
        r"^\s+Current neighbor state:\s+(?P<state>Bidirectional).+?"
        r"^\s+Device (?:ID|name):\s+(?P<remote_device>\S+).+?"
        r"^\s+Port ID:\s+(?P<remote_interface>\S+).+?"
        r"^\s+Neighbor echo \d+ device: (?P<local_device>\S+)",
        re.MULTILINE | re.IGNORECASE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> list[GetUDLDNeighbors]:
        r = []
        try:
            s = self.cli("show udld")
        except self.CLISyntaxError:
            return []
        for p in self.rx_split.split(s):
            v = p.split("\n", 1)
            if len(v) != 2 or not v[1].startswith("---"):
                continue
            local_interface = v[0].strip()
            match = self.rx_entry.search(v[1])
            if not match:
                continue
            r.append(
                {
                    "local_device": match.group("local_device"),
                    "local_interface": local_interface,
                    "remote_device": match.group("remote_device"),
                    "remote_interface": match.group("remote_interface"),
                    "state": match.group("state").upper(),
                }
            )
        return cast("list[GetUDLDNeighbors]", r)
