# ---------------------------------------------------------------------
# HP.ProCurve9xxx.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import HPProCurve9xxxProfile

rx_line = re.compile(
    r"^\d+\s+(?P<ip>\S+)\s+(?P<mac>\S+)\s+(?P<type>\S+)\s+\d+\s+(?P<interface>\S+)"
)


class Script(BaseGetARP[HPProCurve9xxxProfile]):
    name = "HP.ProCurve9xxx.get_arp"

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        s = self.cli("show arp")
        r = []
        for l in s.split("\n"):
            match = rx_line.match(l.strip())
            if not match:
                continue
            type = match.group("type")
            mac = match.group("mac")
            if mac.lower() in ("incomplete", "none") or type.lower() in ("pending", "invalid"):
                continue
            r.append(
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface"),
                }
            )
        return cast("list[GetARPItem]", r)
