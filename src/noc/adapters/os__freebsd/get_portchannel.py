# ---------------------------------------------------------------------
# OS.FreeBSD.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import OSFreeBSDProfile


class Script(BaseGetPortchannel[OSFreeBSDProfile]):
    name = "OS.FreeBSD.get_portchannel"
    cache = True
    rx_if_name = re.compile(
        r"^(?P<ifname>\S+): flags=[0-9a-f]+<(?P<flags>\S+)>( metric \d+)? mtu (?P<mtu>\d+)$"
    )
    rx_if_lagg = re.compile(r"^\tgroups:.+?bridge.*?$")
    rx_if_lagg_p = re.compile(r"^\tlaggproto lacp")
    rx_if_lagg_m = re.compile(r"^\tlaggport: (?P<ifname>\S+) flags=[0-9a-f]+<.*>")

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        self.interfaces = []
        self.iface: dict[str, Any] = {}
        for s in self.cli("ifconfig -v", cached=True).splitlines():
            match = self.rx_if_name.search(s)
            if match:
                if "members" in self.iface:
                    if "type" not in self.iface:
                        self.iface["type"] = "S"
                    self.interfaces.append(self.iface)
                    self.iface = {}
                self.iface["interface"] = match.group("ifname")
            match = self.rx_if_lagg_p.search(s)
            if match:
                self.iface["type"] = "L"
            match = self.rx_if_lagg_m.search(s)
            if match:
                ifname = match.group("ifname")
                if "members" in self.iface:
                    self.iface["members"].append(ifname)
                else:
                    self.iface["members"] = [ifname]
                continue
        if "members" in self.iface:
            if "type" not in self.iface:
                self.iface["type"] = "S"
            self.interfaces.append(self.iface)
        return cast("list[GetPortchannelItem]", self.interfaces)
