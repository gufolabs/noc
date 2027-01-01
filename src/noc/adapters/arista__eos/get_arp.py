# ---------------------------------------------------------------------
# Arista.EOS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import AristaEOSProfile


class Script(BaseGetARP[AristaEOSProfile]):
    name = "Arista.EOS.get_arp"
    rx_line = re.compile(r"^(?P<ip>\d+\.\d+\.\d+\.\d+)\s+\d+\s+(?P<mac>\S+)\s+(?P<interfaces>.+)$")

    def execute(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        s = self.cli("show arp")
        r = []
        for l in s.splitlines():
            match = self.rx_line.match(l.strip())
            if not match:
                continue
            ifaces = match.group("interfaces")
            if "not learned" in ifaces:
                continue
            if ifaces.startswith("Vlan"):
                iface = ifaces.split(",", 1)[0]
            else:
                iface = ifaces
            r.append({"ip": match.group("ip"), "mac": match.group("mac"), "interface": iface})
        return cast("list[GetARPItem]", r)
