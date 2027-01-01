# ---------------------------------------------------------------------
# Eltex.TAU.get_interfaces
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
from noc.core.validators import is_vlan

from .profile import EltexTAUProfile


class Script(BaseGetInterfaces[EltexTAUProfile]):
    name = "Eltex.TAU.get_interfaces"
    cache = True

    rx_sh_int = re.compile(
        r"^(?P<ifname>\S+)\s+Link\sencap:(?P<itype>\S+)\s+(?:HWaddr\s+(?P<mac>\S+)|Loopback)\s*\n"
        r"^(?:\s+inet\s+addr:\s*(?P<ip>\S+)\s+(?:(|\S+\s+)Mask:(?P<mask>\S+))\s*\n)?"
        r"^(?:\s+inet6\s+addr:\s*(?P<ip6>\S+)\s+Scope:\S+\s*\n)?"
        r"^\s+\S.+MTU:(?P<mtu>\S+)",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetInterfaces]:
        interfaces: list[dict[str, Any]] = []
        v = self.cli("ifconfig", cached=True)
        for line in v.split("\n\n"):
            match = self.rx_sh_int.search(line)
            if match:
                ifname = match.group("ifname")
                sub = {
                    "name": ifname,
                    "mtu": match.group("mtu"),
                    "admin_status": True,
                    "oper_status": True,
                    "enabled_afi": ["BRIDGE"],
                }
                if match.group("ip"):
                    ip_address = match.group("ip")
                    ip_subnet = match.group("mask")
                    ip_address = f"{ip_address}/{IPv4.netmask_to_len(ip_subnet)}"
                    sub["enabled_afi"].append("IPv4")
                    sub["ipv4_addresses"] = [ip_address]
                if match.group("ip6"):
                    ip6_address = match.group("ip6")
                    sub["enabled_afi"].append("IPv6")
                    sub["ipv6_addresses"] = [ip6_address]
                if "." in ifname:
                    parent, vlan = ifname.split(".")
                    if is_vlan(vlan):
                        sub["vlan_ids"] = int(vlan)
                    found = False
                    for i in interfaces:
                        if i["name"] == parent:
                            i["subinterfaces"].append(sub)
                            found = True
                            break
                    if found:
                        continue
                iface = {
                    "type": self.profile.get_interface_type(ifname),
                    "name": ifname,
                    "mtu": match.group("mtu"),
                    "admin_status": True,
                    "oper_status": True,
                    "subinterfaces": [],
                }
                if match.group("mac"):
                    mac = match.group("mac")
                    iface["mac"] = mac
                iface["subinterfaces"] = [sub]
                interfaces.append(iface)
        return cast("list[GetInterfaces]", [{"interfaces": interfaces}])
