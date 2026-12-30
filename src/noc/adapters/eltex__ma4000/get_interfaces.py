# ---------------------------------------------------------------------
# Eltex.MA4000.get_interfaces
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

from .profile import EltexMA4000Profile


class Script(BaseGetInterfaces[EltexMA4000Profile]):
    name = "Eltex.MA4000.get_interfaces"

    rx_mgmt = re.compile(
        r"^\s+ip\s+(?P<ip>\S+)\s*\n"
        r"^\s+mask\s+(?P<mask>\S+)\s*\n"
        r"^\s+gateway.+\n"
        r"^\s+vlan\s+(?P<vlan_id>\d+)\s*\n",
        re.MULTILINE,
    )
    rx_mac = re.compile(r"^\s*\*\d\s+\S+\s+MASTER\s+\d+\s+(?P<mac>\S+)", re.MULTILINE)

    def create_iface(self, i, iftype):
        ifname = " ".join(i[0].split())
        if not ifname.startswith(iftype):
            return None
        pvid = i[1]
        if i[4] not in ["none", "N/S"]:
            tagged = self.expand_rangelist(i[4])
        else:
            tagged = []
        untagged = i[5] if is_int(i[5]) else pvid
        iface = {
            "name": ifname,
            "type": "physical",
            "subinterfaces": [
                {"name": ifname, "enabled_afi": ["BRIDGE"], "untagged_vlan": untagged}
            ],
        }
        if tagged:
            iface["subinterfaces"][0]["tagged_vlans"] = tagged
        return iface

    def execute(self, **kwargs: Any) -> list[GetInterfaces]:
        interfaces: list[dict[str, Any]] = []

        lldp = []
        c = self.cli("show lldp configuration")
        if "LLDP state: Enabled" in c:
            t = parse_table(c, allow_wrap=True, footer="PD - port description")
            for i in t:
                ifname = " ".join(i[0].split())
                if "transmit" in i[1] or "receive" in i[1]:
                    lldp.append(ifname)

        c = self.cli("show interface front-port all vlans")
        t = parse_table(c, allow_wrap=True, footer="N/A - interface doesn't exist")
        for i in t:
            iface = self.create_iface(i, "front-port")
            if iface is not None:
                if iface["name"] in lldp:
                    iface["enabled_protocols"] = ["LLDP"]
                interfaces.append(iface)
        for slot in range(16):
            c = self.cli(f"show interface plc-pon-port {int(slot)}/0-7 vlans")
            t = parse_table(c, allow_wrap=True, footer="dummy footer")
            for i in t:
                iface = self.create_iface(i, "plc-pon-port")
                if iface is not None:
                    interfaces.append(iface)

        c = self.cli("show interface slot-channel 0-15 vlans")
        t = parse_table(c, allow_wrap=True, footer="N/A - interface doesn't exist")
        for i in t:
            iface = self.create_iface(i, "slot-channel")
            if iface is not None:
                interfaces.append(iface)

        c = self.cli("show interface slot-port all vlans")
        t = parse_table(c, allow_wrap=True, footer="N/A - interface doesn't exist")
        for i in t:
            iface = self.create_iface(i, "slot-port")
            if iface is not None:
                interfaces.append(iface)
        c = self.cli("show management")
        match = self.ensure_search(self.rx_mgmt, c)
        ip_address = f"{match.group('ip')}/{IPv4.netmask_to_len(match.group('mask'))}"
        iface = {
            "name": "management",
            "type": "SVI",
            "subinterfaces": [
                {
                    "name": "management",
                    "enabled_afi": ["IPv4"],
                    "ipv4_addresses": [ip_address],
                    "vlan_ids": int(match.group("vlan_id")),
                }
            ],
        }
        c = self.cli("show stack")
        match = self.ensure_search(self.rx_mac, c)
        iface["mac"] = match.group("mac")
        iface["subinterfaces"][0]["mac"] = match.group("mac")
        interfaces.append(iface)
        portchannels = self.scripts.get_portchannel()
        for pc in portchannels:
            c = self.cli(f"show interface {pc['interface']} vlans")
            t = parse_table(c, allow_wrap=True, footer="N/A - interface doesn't exist")
            for i in t:
                iface = self.create_iface(i, "port-channel")
                if iface is not None:
                    has_lacp = False
                    iface["type"] = "aggregated"
                    if pc["type"] == "L":
                        has_lacp = True
                        iface["enabled_protocols"] = ["LACP"]
                    interfaces.append(iface)
                    for member in pc["members"]:
                        for i in interfaces:
                            if member == i["name"]:
                                i["aggregated_interface"] = pc["interface"]
                                if has_lacp:
                                    if i["enabled_protocols"]:
                                        i["enabled_protocols"].append("LACP")
                                    else:
                                        i["enabled_protocols"] = ["LACP"]
                                break
        return cast("list[GetInterfaces]", [{"interfaces": interfaces}])
