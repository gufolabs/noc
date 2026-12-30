# ---------------------------------------------------------------------
# AlliedTelesis.AT8000S.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# coded by azhur
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import AlliedTelesisAT8000SProfile


class Script(BaseGetARP[AlliedTelesisAT8000SProfile]):
    name = "AlliedTelesis.AT8000S.get_arp"
    rx_line = re.compile(
        r"^vlan \d+\s+(?P<interface>(?:\d/)?[ge]\d+)\s+(?P<ip>\S+)\s+(?P<mac>[\d:a-f]+)\s+"
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        s = self.cli("show arp")
        r = []
        for l in s.split("\n"):
            match = self.rx_line.match(l.strip())
            if not match:
                continue
            r.append(
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface"),
                }
            )
        return cast("list[GetARPItem]", r)
