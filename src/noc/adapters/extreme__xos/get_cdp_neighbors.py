# ---------------------------------------------------------------------
# Extreme.XOS.get_cdp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python module
# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_cdp_neighbors import BaseGetCDPNeighbors, GetCDPNeighbors

from .profile import ExtremeXOSProfile


class Script(BaseGetCDPNeighbors[ExtremeXOSProfile]):
    name = "Extreme.XOS.get_cdp_neighbors"

    rx_dev_id = re.compile(r"CDP Device ID\s+:\s+(?P<device_id>\S+)")
    rx_entry = re.compile(
        r"^\s*(?P<local_interface>\d+(\:\d+)?)\s+(?P<device_id>\S+)\s+\d+\s+"
        r"Ver\S+\s+(?P<remote_interface>.+)",
        re.MULTILINE,
    )
    rx_ex_stack_port1 = re.compile(r"^Slot:\s*(\d+),\s*Port:\s*(\d+)\s*")
    rx_mac = re.compile(r"^System MAC:\s+(?P<mac>\S+)$", re.MULTILINE)

    def normalize_port(self, port):
        if self.rx_ex_stack_port1.match(port):
            # Format Extreme stack: Slot:  1, Port: 24
            return "{}:{}".format(*self.ensure_match(self.rx_ex_stack_port1, port).groups())
        return port.strip()

    def execute(self, **kwargs: Any) -> GetCDPNeighbors:
        match = self.ensure_search(self.rx_dev_id, self.cli("show cdp"))
        device_id = match.group("device_id")
        if device_id == "System":  # DeviceID is System MAC
            device_id = self.rx_mac.search(self.cli("show switch", cached=True))
            if device_id:
                device_id = device_id.group("mac")

        neighbors = []
        for match in self.rx_entry.finditer(self.cli("show cdp ports")):
            neighbors.append(match.groupdict())
            neighbors[-1]["remote_interface"] = self.normalize_port(
                neighbors[-1]["remote_interface"]
            )
        return cast("GetCDPNeighbors", {"device_id": device_id, "neighbors": neighbors})
