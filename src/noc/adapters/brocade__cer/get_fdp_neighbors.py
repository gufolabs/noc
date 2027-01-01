# ---------------------------------------------------------------------
# Brocade.CER.get_fdp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_fdp_neighbors import BaseGetFDPNeighbors, GetFDPNeighbors

from .profile import BrocadeCERProfile


class Script(BaseGetFDPNeighbors[BrocadeCERProfile]):
    """
    Brocade.CER.get_fdp_neighbors
    """

    name = "Brocade.CER.get_fdp_neighbors"
    rx_entry = re.compile(
        r"Device ID: (?P<device_id>\\S+).+?"
        "Interface:\\s(?P<local_interface>\\S+)\\s+"
        "Port ID \\(outgoing port\\): (?P<remote_interface>\\S+)",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )

    def execute(self, **kwargs: Any) -> GetFDPNeighbors:
        device_id = self.scripts.get_fqdn()
        neighbors = [
            {
                "device_id": match.group("device_id"),
                "local_interface": match.group("local_interface"),
                "remote_interface": match.group("remote_interface"),
            }
            for match in self.rx_entry.finditer(self.cli("show fdp neighbors detail"))
        ]

        return cast("GetFDPNeighbors", {"device_id": device_id, "neighbors": neighbors})
