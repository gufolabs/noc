# ---------------------------------------------------------------------
# DLink.DxS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import DLinkDxSProfile


class Script(BaseGetARP[DLinkDxSProfile]):
    name = "DLink.DxS.get_arp"
    rx_line = re.compile(
        r"^(?P<interface>\S*)\s+(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+"
        r"(?P<mac>\S+)\s+\S+\s*$",
        re.MULTILINE,
    )

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        iface_old = ""
        for match in self.rx_line.finditer(self.cli("show arpentry")):
            mac = match.group("mac")
            if mac == "FF-FF-FF-FF-FF-FF":
                continue
            iface = match.group("interface")
            if not iface:
                # DES-1210-28/ME B2 with firmware 6.09.B047 can hide
                # interface name in some rare cases
                iface = iface_old
            else:
                iface_old = iface
            if (interface is not None) and (interface != iface):
                continue
            r.append({"interface": iface, "ip": match.group("ip"), "mac": mac})
        return cast("list[GetARPItem]", r)
