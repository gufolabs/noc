# ---------------------------------------------------------------------
# Huawei.MA5600T.get_spanning_tree
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_spanning_tree import BaseGetSpanningTree, GetSpanningTree

from .profile import HuaweiMA5600TProfile


class Script(BaseGetSpanningTree[HuaweiMA5600TProfile]):
    name = "Huawei.MA5600T.get_spanning_tree"

    rx_region = re.compile(r"region-name\s+(?P<region>\S+)")
    rx_vlans_to = re.compile(r"\s+to\s+")
    rx_vlans_spaces = re.compile(r"\s{2,}")
    rx_vlans = re.compile(r"^\s+instance\s+(?P<inst>\d+)\s+vlan\s+(?P<vlans>\d+.+)", re.MULTILINE)
    rx_inst_split = re.compile(r"^\s+=+ Instance\s+", re.MULTILINE)
    rx_inst_id = re.compile(r"^\s*(?P<id>\d+)", re.MULTILINE)
    rx_inst = re.compile(
        r"^\s+Bridge\s+Priority\s*:\s*(?P<bridge_priority>\d+)\s+"
        r"MAC Address\s*:\s*(?P<bridge_id>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_ist_root = re.compile(
        r"^\s+IST Root\s+Priority\s*:\s*(?P<root_priority>\d+)\s+"
        r"MAC Address\s*:\s*(?P<root_id>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_cst_root = re.compile(
        r"^\s+CST Root\s+Priority\s*:\s*(?P<root_priority>\d+)\s+"
        r"MAC Address\s*:\s*(?P<root_id>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_root = re.compile(
        r"^\s+Root\s+Priority\s*:\s*(?P<root_priority>\d+)\s+"
        r"MAC Address\s*:\s*(?P<root_id>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_port = re.compile(
        r"^\s*\d+\s+(?P<port>\d+/\s*\d+/\s*\d+)\s+(?P<port_id1>\d+)\s+(?P<port_id2>\d+)",
        re.MULTILINE,
    )
    rx_port_id_state = re.compile(r"\-+\[Port(?P<port_id>\d+)\((?P<state>\S+)\)\]\-+")
    rx_port_rstp_state = re.compile(r" of bridge is (?P<state>\S+)")
    rx_port_role_pri = re.compile(
        r"^\s*Port Role\s+:(?P<role>.+)\n^\s*Port Priority\s+:(?P<priority>\d+)\n", re.MULTILINE
    )
    rx_port_rstp_role_pri = re.compile(
        r"^\s*The port is a\(n\) (?P<role>\S+)\n"
        r"^\s*Port path cost \d+\n"
        r"^\s*Port priority (?P<priority>\d+)\n",
        re.MULTILINE,
    )
    rx_designated = re.compile(
        r"^\s*Desg. Bridge/Port\s+:(?P<designated_bridge_priority>\d+)\."
        r"(?P<designated_bridge_id>\S+)\s+/\s+"
        r"(?P<designated_port_id>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_rstp_designated = re.compile(
        r"^\s*Designated bridge has priority "
        r"(?P<designated_bridge_priority>\d+), "
        r"MAC address (?P<designated_bridge_id>\S+)\n",
        re.MULTILINE,
    )
    rx_edge = re.compile(r"Port Edged\(Admin\)\s*:\s*(?P<edge>\S+)")
    rx_p2p = re.compile(r"Point-to-point\s*:\s*Config=\S+\s+/\s+ Active=(?P<p2p>\S+)")

    PORT_STATE = {
        "Discarding": "discarding",
        "Down": "disabled",
        "DOWN": "disabled",
        "Forwarding": "forwarding",
    }
    PORT_ROLE = {
        "Alternate Port": "alternate",
        "AlternatePort": "alternate",
        "Designated Port": "designated",
        "DesignatedPort": "designated",
        "Disabled Port": "disabled",
        "DisabledPort": "disabled",
        "Root Port": "root",
        "RootPort": "root",
        "Master Port": "master",
        "MasterPort": "master",
    }

    def execute_cli(self, **kwargs) -> GetSpanningTree:
        r = {"mode": "None", "instances": []}
        try:
            c = self.cli("display current-configuration section config")
        except self.CLISyntaxError:
            return cast("GetSpanningTree", r)
        if "stp enable" not in c:
            return cast("GetSpanningTree", r)

        v = self.cli("display stp")
        if "IEEE Multiple Spanning Tree Protocol" in v:
            r["mode"] = "MSTP"
            match = self.rx_region.search(c)
            if match:
                r["configuration"] = {"MSTP": {"region": match.group("region"), "revision": 0}}
            for inst in self.rx_inst_split.split(v):
                instance = {"interfaces": []}
                match = self.rx_inst_id.search(inst)
                if not match:
                    continue
                instance["id"] = int(match.group("id"))
                match = self.ensure_search(self.rx_inst, inst)
                instance.update(match.groupdict())
                if instance["id"] == 0:
                    match = self.ensure_search(self.rx_ist_root, inst)
                    instance.update(match.groupdict())
                else:
                    match = self.rx_cst_root.search(inst)
                    if not match:
                        match = self.ensure_search(self.rx_ist_root, inst)
                    instance.update(match.groupdict())
                vlans = ""
                for i in c.split("\n"):
                    match = self.rx_vlans.search(c)
                    if match:
                        if int(match.group("inst")) == instance["id"]:
                            vlans = match.group("vlans").strip()
                            # 90   to   91
                            vlans = self.rx_vlans_to.sub("-", vlans)
                            # 90  100
                            vlans = self.rx_vlans_spaces.sub(" ", vlans)
                            vlans = vlans.replace(" ", ",")
                            break
                if vlans == "":
                    vlans = "1-4095"
                instance["vlans"] = vlans
                for p in self.rx_port.finditer(inst):
                    ifname = p.group("port").replace(" ", "")
                    p1 = self.cli(
                        f"display stp instance {int(instance['id'])} port {ifname}",
                        allow_empty_response=False,
                    )
                    if "spanning tree protocol is disabled" in p1:
                        continue
                    iface = {"interface": ifname}
                    iface["port_id"] = p.group("port_id1") + "." + p.group("port_id2")
                    match = self.rx_port_rstp_state.search(p1)
                    if not match:
                        match = self.ensure_search(self.rx_port_id_state, p1)
                    iface["state"] = self.PORT_STATE[match.group("state")]
                    match = self.ensure_search(self.rx_port_role_pri, p1)
                    iface["role"] = self.PORT_ROLE[match.group("role").replace("CIST ", "")]
                    iface["priority"] = match.group("priority")
                    match = self.ensure_search(self.rx_designated, p1)
                    iface.update(match.groupdict())
                    match = self.rx_edge.search(p1)
                    if match:
                        iface["edge"] = match.group("edge") != "disabled"
                    else:
                        iface["edge"] = False
                    match = self.rx_p2p.search(p1)
                    if match:
                        iface["point_to_point"] = match.group("p2p") == "true"
                    else:
                        iface["point_to_point"] = False
                    instance["interfaces"].append(iface)

                r["instances"].append(instance)
        elif "IEEE Rapid Spanning Tree protocol" in v:
            r["mode"] = "RSTP"
            instance = {"id": 0, "vlans": "1-4095", "interfaces": []}
            match = self.ensure_search(self.rx_root, v)
            instance.update(match.groupdict())
            match = self.ensure_search(self.rx_inst, v)
            instance.update(match.groupdict())
            for p in self.rx_port.finditer(v):
                ifname = p.group("port").replace(" ", "")
                p1 = self.cli(f"display stp port {ifname}")
                if "spanning tree protocol is disabled" in p1:
                    continue
                iface = {"interface": ifname}
                iface["port_id"] = p.group("port_id1") + "." + p.group("port_id2")
                match = self.ensure_search(self.rx_port_rstp_state, p1)
                iface["state"] = self.PORT_STATE[match.group("state")]
                match = self.ensure_search(self.rx_port_rstp_role_pri, p1)
                iface["role"] = self.PORT_ROLE[match.group("role").replace("CIST ", "")]
                iface["priority"] = match.group("priority")
                match = self.ensure_search(self.rx_rstp_designated, p1)
                iface.update(match.groupdict())
                iface["designated_port_id"] = (
                    f"{int(iface['designated_bridge_priority']):004X}.{iface['designated_bridge_id'][-4:]}"
                )
                if "The port is a non-edge port" in p1:
                    iface["edge"] = False
                else:
                    iface["edge"] = True
                if "Connected to a point-to-point" in p1:
                    iface["point_to_point"] = True
                else:
                    iface["point_to_point"] = False
                instance["interfaces"].append(iface)

            r["instances"].append(instance)

        return cast("GetSpanningTree", r)
