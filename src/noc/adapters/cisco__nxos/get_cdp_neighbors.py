# ---------------------------------------------------------------------
# Cisco.NXOS.get_cdp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_cdp_neighbors import BaseGetCDPNeighbors, GetCDPNeighbors

from .profile import CiscoNXOSProfile


class Script(BaseGetCDPNeighbors[CiscoNXOSProfile]):
    name = "Cisco.NXOS.get_cdp_neighbors"
    rx_entry = re.compile(
        r"Device ID:\s?(?P<device_id>\S+).+?"
        r"Interface: (?P<local_interface>\S+),\s+Port ID "
        r"\(outgoing port\): (?P<remote_interface>\S+)",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )

    def execute(self, **kwargs: Any) -> GetCDPNeighbors:
        device_id_own = self.scripts.get_fqdn()
        # Get neighbors
        neighbors = []

        for match in self.rx_entry.finditer(self.cli("show cdp neighbors detail | no-more")):
            device_id = match.group("device_id")
            if "(" in device_id:
                device_id = device_id.split("(")[0]
            neighbors.append(
                {
                    "device_id": device_id,
                    "local_interface": match.group("local_interface"),
                    "remote_interface": match.group("remote_interface"),
                }
            )
        return cast("GetCDPNeighbors", {"device_id": device_id_own, "neighbors": neighbors})
