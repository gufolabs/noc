# ----------------------------------------------------------------------
# Alcatel.AOS.get_arp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import AlcatelAOSProfile

rx_line = re.compile(
    r"^\s*(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+\S+\s+(?:P|A|V){,3}\s+(?P<interface>\d\S+)",
    re.MULTILINE,
)


class Script(BaseGetARP[AlcatelAOSProfile]):
    name = "Alcatel.AOS.get_arp"

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        return cast(
            "list[GetARPItem]",
            [
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface"),
                }
                for match in rx_line.finditer(self.cli("show arp"))
            ],
        )
