# ---------------------------------------------------------------------
# AlliedTelesis.AT8100.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# coded by azhur
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import AlliedTelesisAT8100Profile


class Script(BaseGetARP[AlliedTelesisAT8100Profile]):
    name = "AlliedTelesis.AT8100.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>\S+)\s+(?P<mac>\S+)\s+(?P<interface>vlan\d+)\s+"
        r"(?P<port>port\d\S+)\s+\S+\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        v = self.cli("show arp")
        return cast(
            "list[GetARPItem]",
            [
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface"),
                }
                for match in self.rx_line.finditer(v)
            ],
        )
