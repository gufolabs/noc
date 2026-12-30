# ---------------------------------------------------------------------
# Zhone.MXK.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import ZhoneMXKProfile


class Script(BaseGetARP[ZhoneMXKProfile]):
    name = "Zhone.MXK.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>\d\S+)\s+(?P<mac>\S+)\s+\d+\s+\d+\s+\d+\s+(?P<interface>\S+)\s*\n", re.MULTILINE
    )

    def execute(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        for match in self.rx_line.finditer(self.cli("ip arpshow")):
            if match.group("mac") == "<incomplete>" or match.group("interface") == "coreEnd":
                continue
            r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
