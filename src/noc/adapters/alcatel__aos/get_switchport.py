# ----------------------------------------------------------------------
# Alcatel.AOS.get_switchport
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_switchport import BaseGetSwitchport, GetSwitchportItem

from .profile import AlcatelAOSProfile


class Script(BaseGetSwitchport[AlcatelAOSProfile]):
    name = "Alcatel.AOS.get_switchport"
    rx_line = re.compile(
        r"\n\s+(?P<interface>\S+)\s+(?P<status>\S+)\s+(?:10000|1000|100|-)\s+", re.MULTILINE
    )
    rx_line_vlan = re.compile(
        r"^\s+(?P<vlan>\d+)\s+(?P<interface>\S+)\s+(?P<vlan_type>\S+)\s+(?P<status>\S+)$",
        re.MULTILINE,
    )
    rx_line_vlan_ag = re.compile(
        r"^\s+(?P<vlan>\S+)\s+(?P<vlan_type>\S+)\s+(forwarding|inactive)$", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetSwitchportItem]:
        r = []
        members = []

        iface_vlans = {}
        portchannel_members = {}
        for pc in self.scripts.get_portchannel():
            members = []
            i = pc["interface"]
            if i:
                cli_ag = self.cli(f"show vlan port {i}")
                tagget = []
                untagged = None
                for match_ag in self.rx_line_vlan_ag.finditer(cli_ag):
                    vlan = match_ag.group("vlan")
                    vlan_type = match_ag.group("vlan_type")
                    if vlan_type == "default":
                        untagged = vlan
                    if vlan_type == "qtagged":
                        tagget.append(vlan)
                shortname = self.profile.convert_interface_name(i)
                for p in self.scripts.get_portchannel():
                    if p["interface"] == shortname:
                        members = p["members"]
                r.append(
                    {
                        "interface": f"Ag {i}",
                        "status": "enabled",
                        "description": "",
                        "802.1Q Enabled": "True",
                        "802.1ad Tunnel": False,
                        "tagged": tagget,
                        "members": members,
                    }
                )
                if untagged:
                    r[-1]["untagged"] = untagged
        if members:
            for m in pc["members"]:
                portchannel_members[m] = i
        for match in self.rx_line_vlan.finditer(self.cli("show vlan port")):
            members = []
            interface = match.group("interface")
            if interface not in iface_vlans:
                iface_vlans[interface] = {"tagged": []}
            vlan_type = match.group("vlan_type")
            if vlan_type == "default":
                iface_vlans[interface]["untagged"] = match.group("vlan")
            if vlan_type == "qtagged":
                iface_vlans[interface]["tagged"].append(match.group("vlan"))
        for match in self.rx_line.finditer(self.cli("show interfaces status")):
            interface = match.group("interface")
            if interface not in portchannel_members:
                i = {
                    "interface": interface,
                    "status": match.group("status") == "enabled",
                    "description": "",
                    "802.1Q Enabled": "True",
                    "802.1ad Tunnel": False,
                    "tagged": iface_vlans[interface]["tagged"] if interface in iface_vlans else [],
                    "members": members,
                }
                if interface in iface_vlans and "untagged" in iface_vlans[interface]:
                    i["untagged"] = iface_vlans[interface]["untagged"]
                r.append(i)
        return cast("list[GetSwitchportItem]", r)
