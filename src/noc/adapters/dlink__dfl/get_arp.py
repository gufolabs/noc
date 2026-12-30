# ---------------------------------------------------------------------
# DLink.DFL.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import DLinkDFLProfile


class Script(BaseGetARP[DLinkDFLProfile]):
    name = "DLink.DFL.get_arp"
    rx_iface = re.compile(r"^ARP cache of iface (?P<interface>\S+)")
    rx_line = re.compile(
        r"^\s+\S+\s+(?P<ip>\d+\.\d+\.\d+\.\d+)\s+=\s+(?P<mac>\S+)\s+Expire=\d+$",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        iface = ""
        for l in self.cli("arp").splitlines():
            match_iface = self.rx_iface.match(l)
            if match_iface:
                iface = match_iface.group("interface")
            match_line = self.rx_line.match(l)
            if match_line:
                ip = match_line.group("ip")
                mac = match_line.group("mac")
                if iface:
                    r.append({"ip": ip, "mac": mac, "interface": iface})
        return cast("list[GetARPItem]", r)
