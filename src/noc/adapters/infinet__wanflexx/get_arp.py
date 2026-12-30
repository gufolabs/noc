# ---------------------------------------------------------------------
# InfiNet.WANFlexX.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import InfiNetWANFlexXProfile


class Script(BaseGetARP[InfiNetWANFlexXProfile]):
    name = "InfiNet.WANFlexX.get_arp"
    rx_arp = re.compile(
        r"^(?P<ip>\S+)\s+at\s+(?P<mac>[0-9a-fA-F]+)\s+via\s+(?P<interface>\S+)$", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        arp = self.cli("arp view")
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
