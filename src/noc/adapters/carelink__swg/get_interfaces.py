# ---------------------------------------------------------------------
# Carelink.SWG.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces
from noc.core.ip import IPv4
from noc.core.text import parse_table
from noc.core.validators import is_int

from .profile import CarelinkSWGProfile


class Script(BaseGetInterfaces[CarelinkSWGProfile]):
    name = "Carelink.SWG.get_interfaces"

    rx_lldp = re.compile(r"^(?P<port>\d+)\s+Enabled", re.MULTILINE)
    rx_ctp = re.compile(r"^(?P<port>\d+)\s+\S+\s+Enabled", re.MULTILINE)
    rx_ipif = re.compile(
        r"^IP Address\s+: (?P<ip>\S+)\s*\n"
        r"^IP Mask\s+: (?P<mask>\S+)\s*\n"
        r"^IP Router\s+: .+\n"
        r"^DNS Server\s+: .+\n"
        r"^VLAN ID\s+: (?P<vlan_id>\d+)\s*\n",
        re.MULTILINE,
    )

    def get_lldp(self):
        try:
            return self.rx_lldp.findall(self.cli("show lldp"))
        except self.CLISyntaxError:
            return []

    def get_ctp(self):
        try:
            v = self.cli("show loopback-detection config")
            if "Loop Protection  : Enabled" not in v:
                return []
        except self.CLISyntaxError:
            return []
        try:
            v = self.cli("show loopback-detection status")
            return self.rx_ctp.findall(v)
        except self.CLISyntaxError:
            return []

    def execute(self, **kwargs: Any) -> list[GetInterfaces]:
        interfaces = []
        lldp = self.get_lldp()
        ctp = self.get_ctp()
        for i in parse_table(self.cli("show interface  switchport")):
            iface = {
                "name": i[0],
                "type": "physical",
                "enabled_protocols": [],
                "subinterfaces": [{"name": i[0], "enabled_afi": ["BRIDGE"], "untagged_vlan": i[1]}],
            }
            if i[0] in lldp:
                iface["enabled_protocols"].append("LLDP")
            if i[0] in ctp:
                iface["enabled_protocols"].append("CTP")
            interfaces.append(iface)
        for v in parse_table(self.cli("show vlan"), max_width=80):
            if not is_int(v[0]):
                continue
            vlan_id = v[0]
            ports = self.expand_rangelist(v[2])
            for i in interfaces:
                if i["subinterfaces"][0]["untagged_vlan"] == vlan_id:
                    continue
                name = i["name"]
                if not isinstance(name, str) or not is_int(name):
                    continue
                if int(name) in ports:
                    if "tagged_vlans" in i["subinterfaces"][0]:
                        s0: dict[str, Any] = cast("dict[str, Any]", i["subinterfaces"][0])
                        s0["tagged_vlans"].append(vlan_id)
                    else:
                        i["subinterfaces"][0]["tagged_vlans"] = [vlan_id]
        mac = self.scripts.get_chassis_id()[0]["first_chassis_mac"]
        match = self.ensure_search(self.rx_ipif, self.cli("show ip interface"))
        ip = match.group("ip")
        mask = match.group("mask")
        ip_address = f"{ip}/{IPv4.netmask_to_len(mask)}"
        iface = {
            "name": "mgmt",
            "type": "SVI",
            "mac": mac,
            "subinterfaces": [
                {
                    "name": "mgmt",
                    "vlan_ids": match.group("vlan_id"),
                    "ipv4_addresses": [ip_address],
                    "enabled_afi": ["IPv4"],
                    "mac": mac,
                }
            ],
        }
        interfaces.append(iface)
        return cast("list[GetInterfaces]", [{"interfaces": interfaces}])
