# ----------------------------------------------------------------------
# Cisco.SMB.get_cdp_neighbors
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_cdp_neighbors import BaseGetCDPNeighbors, GetCDPNeighbors

from .profile import CiscoSMBProfile


class Script(BaseGetCDPNeighbors[CiscoSMBProfile]):
    name = "Cisco.SMB.get_cdp_neighbors"
    rx_entry = re.compile(
        r"Device-ID:\s*(?P<device_id>\S+).+?"
        r"Interface: (?P<local_interface>\S+),\s+"
        r"Port ID\s*\(outgoing port\):\s*(?P<remote_interface>\S+).+?"
        r"IP (?P<remote_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})",
        re.MULTILINE | re.DOTALL,
    )

    def execute_cli(self, **kwargs: Any) -> GetCDPNeighbors:
        device_id = self.scripts.get_fqdn()
        # Get neighbors
        neighbors = []
        c = self.cli("show cdp neighbors detail")
        neighbors.extend(
            {
                "device_id": match.group("device_id"),
                "local_interface": match.group("local_interface"),
                "remote_interface": match.group("remote_interface"),
                "remote_ip": match.group("remote_ip"),
            }
            for match in self.rx_entry.finditer(c)
        )
        return cast("GetCDPNeighbors", {"device_id": device_id, "neighbors": neighbors})
