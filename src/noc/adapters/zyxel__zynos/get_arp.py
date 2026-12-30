# ---------------------------------------------------------------------
# Zyxel.ZyNOS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import ZyxelZyNOSProfile


class Script(BaseGetARP[ZyxelZyNOSProfile]):
    name = "Zyxel.ZyNOS.get_arp"
    rx_arp = re.compile(r"^\s+\d+\s+(?P<ip>\S+)\s+(?P<mac>\S+)\s+(?P<interface>\d+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        arp = self.cli("show ip arp")
        return cast(
            "list[GetARPItem]",
            [
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface"),
                }
                for match in self.rx_arp.finditer(arp)
            ],
        )
