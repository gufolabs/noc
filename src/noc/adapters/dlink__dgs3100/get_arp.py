# ---------------------------------------------------------------------
# DLink.DGS3100.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import DLinkDGS3100Profile


class Script(BaseGetARP[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_arp"
    rx_line = re.compile(
        r"^(?P<interface>\S+)\s+(?P<ip>[0-9]+\.[0-9]+"
        r"\.[0-9]+\.[0-9]+)\s+(?P<mac>\S+)\s+\S+\s*$",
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
                for match in self.rx_line.finditer(self.cli("show arpentry"))
            ],
        )
