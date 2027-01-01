# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseGetARP[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.get_arp"
    rx_line = re.compile(
        r"^Internet\s+(?P<ip>\S+)\s+(\d+|\-\-)\s+(?P<mac>\S+)\s+arpa\s+(?P<interface>.+)\s*$",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        return cast(
            "list[GetARPItem]",
            [
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface").strip(),
                }
                for match in self.rx_line.finditer(self.cli("show arp"))
            ],
        )
