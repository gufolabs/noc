# ---------------------------------------------------------------------
# Brocade.ADX.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import BrocadeADXProfile


class Script(BaseGetARP[BrocadeADXProfile]):
    name = "Brocade.ADX.get_arp"

    rx_line = re.compile(r"^\d+\s+(?P<ip>\S+)\s+(?P<mac>\S+)\s+\S+\s+\d+(?:\s+(?P<interface>\S+))")

    def execute(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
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
