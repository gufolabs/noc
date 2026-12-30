# ---------------------------------------------------------------------
# Cisco.SANOS.get_cdp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_cdp_neighbors import BaseGetCDPNeighbors, GetCDPNeighbors

from .profile import CiscoSANOSProfile


class Script(BaseGetCDPNeighbors[CiscoSANOSProfile]):
    name = "Cisco.SANOS.get_cdp_neighbors"
    rx_entry = re.compile(
        r"Device ID: (?P<device_id>\S+).+? IP address: (?P<remote_ip>\S+).+?"
        r"Interface: (?P<local_interface>\S+),\s+Port ID \(outgoing port\): (?P<remote_interface>\S+)",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    oid_cdp = "1.3.6.1.4.1.9.9.23.1.2.1.1"

    def execute(self, **kwargs: Any) -> GetCDPNeighbors:
        device_id = self.scripts.get_fqdn()
        # Get neighbors
        neighbors = []
        if self.has_snmp():
            with suppress(TimeoutError):
                res = {}
                vif = self.snmp.get_table("1.3.6.1.2.1.31.1.1.1.1")
                r = self.snmp.getnext(self.oid_cdp)
                loid = len(self.oid_cdp) + 1
                for v, dv in r:
                    f, j, jo = v[loid:].split(".")
                    res.setdefault((vif[int(j)], jo), {})[f] = dv
                for ii in res:
                    with suppress(Exception):
                        msg = res[ii]["4"]
                        neighbors.append(
                            {
                                "device_id": res[ii]["6"],
                                "local_interface": self.profile.convert_interface_name(ii[0]),
                                "remote_interface": self.profile.convert_interface_name(
                                    res[ii]["7"]
                                ),
                                "remote_ip": f"{ord(msg[0])}.{ord(msg[1])}.{ord(msg[2])}.{ord(msg[3])}",
                                "platform": res[ii]["8"],
                            }
                        )
                return cast("GetCDPNeighbors", {"device_id": device_id, "neighbors": neighbors})
        neighbors.extend(
            {
                "device_id": match.group("device_id"),
                "local_interface": match.group("local_interface"),
                "remote_interface": match.group("remote_interface"),
                "remote_ip": match.group("remote_ip"),
            }
            for match in self.rx_entry.finditer(self.cli("show cdp neighbors detail"))
        )
        return cast("GetCDPNeighbors", {"device_id": device_id, "neighbors": neighbors})
