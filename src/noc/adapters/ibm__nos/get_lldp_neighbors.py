# ---------------------------------------------------------------------
# IBM.NOS.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors, GetLLDPNeighbors
from noc.core.interface.parameter import (
    MACAddressParameter,
)
from noc.core.validators import is_int, is_ipv4

from .profile import IBMNOSProfile


class Script(BaseGetLLDPNeighbors[IBMNOSProfile]):
    name = "IBM.NOS.get_lldp_neighbors"

    rx_lldp = re.compile(
        r"^(?P<local_port>\S+)\s+\|\s+\d+\s+\|\s+(?P<remote_id>\S+|.{17})"
        r"\s+\|\s(?P<remote_port>\S+)\s+\|\s+(?P<remote_n>\S+)\s*\|",
        re.MULTILINE,
    )

    rx_mac = re.compile(r"(?:(?:\d|\w){2}[\-\s\:]){5}(?:\d|\w){2}")

    def execute_cli(self, **kwargs: Any) -> list[GetLLDPNeighbors]:
        r = []
        try:
            v = self.cli("show lldp remote-device | begin LocalPort")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        if v:
            for match in self.rx_lldp.finditer(v):
                local_port = match.group("local_port")
                remote_chassis_id = match.group("remote_id")
                remote_chassis_id_subtype = 4
                remote_port = match.group("remote_port")
                rn = match.group("remote_n")
                remote_port_subtype = 5
                if self.rx_mac.match(remote_port):
                    remote_port = MACAddressParameter().clean(remote_port)
                    remote_port_subtype = 3
                elif is_ipv4(remote_port):
                    remote_port_subtype = 4
                elif is_int(remote_port):
                    remote_port_subtype = 7
                if self.rx_mac.match(remote_chassis_id):
                    remote_chassis_id = remote_chassis_id.replace(" ", "-")
                    remote_chassis_id = MACAddressParameter().clean(remote_chassis_id)
                    remote_chassis_id_subtype = 3
                n = {
                    "remote_port": remote_port,
                    "remote_port_subtype": remote_port_subtype,
                    "remote_chassis_id": remote_chassis_id,
                    "remote_chassis_id_subtype": remote_chassis_id_subtype,
                    "remote_system_name": rn,
                }
                i = {"local_interface": local_port, "neighbors": [n]}
                r.append(i)
        return cast("list[GetLLDPNeighbors]", r)
