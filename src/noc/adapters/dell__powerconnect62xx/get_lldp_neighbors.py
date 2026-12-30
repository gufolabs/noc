# ---------------------------------------------------------------------
# Dell.Powerconnect62xx.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors, GetLLDPNeighbors

from .profile import DellPowerconnect62xxProfile


class Script(BaseGetLLDPNeighbors[DellPowerconnect62xxProfile]):
    name = "Dell.Powerconnect62xx.get_lldp_neighbors"

    rx_line = re.compile(
        r"^(?P<interface>\d+\S+)\s+(?P<rem_id>\d+)\s+(?P<chassis_id>\S+)\s+"
        r"(?P<port_id>\d+\S*)\s+(?P<system_name>\S+)\s*$",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetLLDPNeighbors]:
        r = []
        try:
            v = self.cli("show lldp remote-device all")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        # For each interface
        for match in self.rx_line.finditer(v):
            i = {"local_interface": match.group("interface"), "neighbors": []}
            neighbor = {
                "remote_chassis_id_subtype": match.group("rem_id"),
                "remote_chassis_id": match.group("chassis_id"),
                "remote_port": match.group("port_id"),
                "remote_system_name": match.group("system_name"),
            }
            i["neighbors"].append(neighbor)
            r.append(i)
        return cast("list[GetLLDPNeighbors]", r)
