# ---------------------------------------------------------------------
# Polygon.IOS.get_arp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import PolygonIOSProfile


class Script(BaseGetARP[PolygonIOSProfile]):
    name = "Polygon.IOS.get_arp"
    cache = True

    rx_line = re.compile(r"^(?P<ip>\d\S+)\s+(?:\S+)\s+(?P<mac>\S+)\s(?P<interface>\S+)")

    def execute_cli(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        if vrf:
            s = self.cli(f"show ip arp vrf {vrf}")
        else:
            s = self.cli("show arp")
        r = []
        for l in s.split("\n"):
            match = self.rx_line.match(l.strip())
            if not match:
                continue
            mac = match.group("mac")
            if mac.lower() == "incomplete":
                r.append({"ip": match.group("ip"), "mac": None, "interface": None})
            else:
                r.append(
                    {
                        "ip": match.group("ip"),
                        "mac": match.group("mac"),
                        "interface": match.group("interface"),
                    }
                )
        return cast("list[GetARPItem]", r)
