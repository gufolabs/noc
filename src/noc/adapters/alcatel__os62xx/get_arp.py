# ----------------------------------------------------------------------
# Alcatel.OS62xx.get_arp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import AlcatelOS62xxProfile


class Script(BaseGetARP[AlcatelOS62xxProfile]):
    name = "Alcatel.OS62xx.get_arp"

    rx_line = re.compile(
        r"^\s*(?:vlan \d+\s+)?(?P<interface>g?e?\d\S*)\s+(?P<ip>\d\S+)\s+"
        r"(?P<mac>\S+)\s+(?:[Dd]ynamic|[Ss]tatic)",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        return cast(
            "list[GetARPItem]",
            [
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface"),
                }
                for match in self.rx_line.finditer(self.cli("show arp"))
            ],
        )
