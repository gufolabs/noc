# ---------------------------------------------------------------------
# HP.ProCurve9xxx.get_spanning_tree
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_spanning_tree import BaseGetSpanningTree, GetSpanningTree

from .profile import HPProCurve9xxxProfile


class Script(BaseGetSpanningTree[HPProCurve9xxxProfile]):
    name = "HP.ProCurve9xxx.get_spanning_tree"

    rx_port = re.compile(r"\d+\/\d+")
    rx_glob_stp = re.compile(
        r"(?P<vlan_id>\d+)\s+(?P<root_id>[0-9a-f]+)\s+(?P<root_cost>\d+)\s+(?P<root_port>[0-9a-z/]+)\s+"
        r"(?P<priority>[0-9a-f]+)\s+(\d+\s+){6}\s+(?P<bridge_address>[0-9a-f]+)",
        re.DOTALL | re.IGNORECASE | re.MULTILINE,
    )
    rx_dpi = re.compile(r"Interface:\s(?P<dpi>[0-9/]+)")

    def process_pvst(self, cli_stp, proto):
        sep = "Global STP (IEEE 802.1D) Parameters:"
        dsep = "======================================================================"
        r = {"mode": proto, "instances": []}

        detail = self.cli("show span detail")
        for E in cli_stp.split(sep)[1:]:
            match = self.ensure_search(self.rx_glob_stp, E)
            interfaces = []
            for line in E.split("\n"):
                if self.rx_port.match(line):
                    i = line.split()
                    state = i[3].lower()
                    vlan = match.group("vlan_id")
                    interface = i[0]

                    pos = detail.find(f"VLAN {vlan}")
                    v = detail[pos:].split(dsep)[1]
                    p = v.find(f"Port {interface}")
                    if self.rx_dpi.search(v[p:]):
                        dpi = self.ensure_search(self.rx_dpi, v[p:]).group("dpi")
                    else:
                        dpi = 0
                    #                    if not state == "disabled":
                    #                        di = self.cli("show span detail vlan %s ethernet %s" % (vlan,interface))
                    #                        dpi = dpi_rx.search(di).group('dpi')
                    #                    else:
                    #                        dpi = 0
                    interfaces.append(
                        {
                            "interface": interface,
                            "port_id": 0,
                            # Interface state
                            "state": state if state != "blocking" else "discarding",
                            "priority": i[1],
                            # Designated bridge ID
                            "designated_bridge_id": i[7][4:],
                            "designated_bridge_priority": i[7][:4],
                            "designated_port_id": f"{i[1]}.{dpi}",
                            "point_to_point": 0,
                            "edge": 0,
                            "role": "unknown",
                        }
                    )

            r["instances"].append(
                {
                    "id": vlan,
                    "vlans": vlan,
                    "root_id": match.group("root_id")[4:],
                    "root_priority": match.group("root_id")[:4],
                    "bridge_id": match.group("bridge_address"),
                    "bridge_priority": match.group("priority"),
                    "interfaces": interfaces,
                }
            )

        return r

    def execute(self, **kwargs: Any) -> GetSpanningTree:
        v = self.cli("show span")
        return self.process_pvst(v, proto="PVST+")
