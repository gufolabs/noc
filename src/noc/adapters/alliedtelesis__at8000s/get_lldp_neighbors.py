# ---------------------------------------------------------------------
# AlliedTelesis.AT8000S.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors, GetLLDPNeighbors
from noc.core.text import parse_table
from noc.core.validators import is_ipv4, is_ipv6, is_mac

from .profile import AlliedTelesisAT8000SProfile


class Script(BaseGetLLDPNeighbors[AlliedTelesisAT8000SProfile]):
    name = "AlliedTelesis.AT8000S.get_lldp_neighbors"

    blank_line = re.compile(r"^\s{77,79}\n", re.MULTILINE)
    rx_sysdescr = re.compile(r"^System description: (?P<descr>.+)\n", re.MULTILINE)
    rx_portdescr = re.compile(r"^Port description: (?P<descr>.+)\n", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetLLDPNeighbors]:
        r = []
        try:
            v = self.cli("show lldp neighbors")
            # This is strange behavior, but it helps us
            v = self.blank_line.sub("", v)
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        t = parse_table(v, allow_wrap=True, allow_extend=True)
        for i in t:
            chassis_id = i[1]
            if is_ipv4(chassis_id) or is_ipv6(chassis_id):
                chassis_id_subtype = 5
            elif is_mac(chassis_id):
                chassis_id_subtype = 4
            else:
                chassis_id_subtype = 7
            port_id = i[2]
            if is_ipv4(port_id) or is_ipv6(port_id):
                port_id_subtype = 4
            elif is_mac(port_id):
                port_id_subtype = 3
            else:
                port_id_subtype = 7
            caps = 0
            for c in i[4].split(","):
                c = c.strip()
                if c:
                    caps |= {"O": 1, "P": 2, "B": 4, "W": 8, "R": 16, "T": 32, "C": 64, "S": 128}[c]
            neighbor = {
                "remote_chassis_id": chassis_id,
                "remote_chassis_id_subtype": chassis_id_subtype,
                "remote_port": port_id,
                "remote_port_subtype": port_id_subtype,
                "remote_capabilities": caps,
            }
            if i[3]:
                neighbor["remote_system_name"] = i[3]
            s = self.cli(f"show lldp neighbors ethernet {i[0]}")
            match = self.rx_sysdescr.search(s)
            if match:
                neighbor["remote_system_description"] = match.group("descr").strip()
            match = self.rx_portdescr.search(s)
            if match:
                neighbor["remote_port_description"] = match.group("descr").strip()
            r.append({"local_interface": i[0], "neighbors": [neighbor]})
        return cast("list[GetLLDPNeighbors]", r)
