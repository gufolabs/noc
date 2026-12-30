# ---------------------------------------------------------------------
# Cisco.IOSXR.get_cdp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_cdp_neighbors import BaseGetCDPNeighbors, GetCDPNeighbors

from .profile import CiscoIOSXRProfile


class Script(BaseGetCDPNeighbors[CiscoIOSXRProfile]):
    name = "Cisco.IOSXR.get_cdp_neighbors"
    rx_split = re.compile("^--------+\n", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetCDPNeighbors:
        device_id = self.scripts.get_fqdn()
        s = self.cli("show cdp neighbors detail")
        r = []
        for n in self.rx_split.split(s)[1:]:
            neighbor = {}
            for l in n.splitlines():
                sl = l.lower()
                if sl.startswith("device id"):
                    neighbor["device_id"] = l.split(":", 1)[-1].strip()
                elif sl.startswith("interface"):
                    neighbor["local_interface"] = l.split(":", 1)[-1].strip()
                elif sl.startswith("port id"):
                    neighbor["remote_interface"] = l.split(":", 1)[-1].strip()
            r.append(neighbor)
        return cast("GetCDPNeighbors", {"device_id": device_id, "neighbors": r})
