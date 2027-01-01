# ----------------------------------------------------------------------
# 3Com.SuperStack3_4500.get_arp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import _3ComSuperStack34500Profile


class Script(BaseGetARP[_3ComSuperStack34500Profile]):
    name = "3Com.SuperStack3_4500.get_arp"
    cache = True

    rx_line = re.compile(
        r"^(?P<ip>\S+)\s+(?P<mac>\S+)\s+\d+\s+(?P<interface>\S+)\s+\d+\s+\S$", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        for match in self.rx_line.finditer(self.cli("display arp")):
            mac = match.group("mac")
            if mac.lower() == "incomplete":
                r.append({"ip": match.group("ip"), "mac": None, "interface": None})
            else:
                r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
