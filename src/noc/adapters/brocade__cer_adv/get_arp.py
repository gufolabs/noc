# ---------------------------------------------------------------------
# Brocade.CER-ADV.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import BrocadeCERADVProfile


class Script(BaseGetARP[BrocadeCERADVProfile]):
    name = "Brocade.CER-ADV.get_arp"
    rx_line = re.compile(
        "^\\d+\\s+(?P<ip>\\S+)\\s+(?P<mac>\\S+)\\s+(?P<type>\\S+)\\s+\\d+\\s+(?P<interface>\\S+)"
    )

    def execute(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        if vrf:
            s = self.cli(f"show arp vrf {vrf}")
        else:
            s = self.cli("show arp")
        r = []
        for l in s.splitlines():
            match = self.rx_line.match(l.strip())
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
