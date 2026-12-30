# ---------------------------------------------------------------------
# BDCOM.xPON.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import BDCOMxPONProfile


class Script(BaseGetARP[BDCOMxPONProfile]):
    name = "BDCOM.xPON.get_arp"

    rx_line = re.compile(
        r"^\s+IP\s+(?P<ip>\S+)\s+(?:\-|\d+)\s+(?P<mac>\S+)\s+ARPA\s+(?P<interface>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        for match in self.rx_line.finditer(self.cli("show arp")):
            if "(" in match.group("interface"):
                svi, _phys = match.group("interface").split("(")
                r.append(
                    {
                        "ip": match.group("ip"),
                        "mac": match.group("mac"),
                        "interface": self.profile.convert_interface_name(svi),
                    }
                )
            else:
                r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
