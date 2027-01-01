# ---------------------------------------------------------------------
# TPLink.T2600G.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import TPLinkT2600GProfile


class Script(BaseGetARP[TPLinkT2600GProfile]):
    name = "TPLink.T2600G.get_arp"

    rx_line = re.compile(r"^(?P<iface>\S+)\s+(?P<ip>[0-9\.]+)\s+(?P<mac>[0-9a-f\:]+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        cmd = self.cli("show arp")
        r.extend(
            {
                "ip": match.group("ip"),
                "mac": match.group("mac"),
                "interface": match.group("iface"),
            }
            for match in self.rx_line.finditer(cmd)
        )
        return cast("list[GetARPItem]", r)
