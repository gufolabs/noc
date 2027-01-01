# ---------------------------------------------------------------------
# OS.FreeBSD.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import OSFreeBSDProfile


class Script(BaseGetARP[OSFreeBSDProfile]):
    name = "OS.FreeBSD.get_arp"
    rx_line = re.compile(
        r"^\S+\s+\((?P<ip>\S+)\)\s+\S+\s+(?P<mac>[0-9a-fA-F:]+)\s+\S+\s+(?P<interface>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        s = self.cli("arp -an")
        return cast(
            "list[GetARPItem]",
            [
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface"),
                }
                for match in self.rx_line.finditer(s)
                if match.group("mac") != "FF:FF:FF:FF:FF:FF"
            ],
        )
