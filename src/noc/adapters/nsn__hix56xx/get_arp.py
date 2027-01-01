# ---------------------------------------------------------------------
# NSN.hiX56xx.get_arp
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import NSNhiX56xxProfile


class Script(BaseGetARP[NSNhiX56xxProfile]):
    name = "NSN.hiX56xx.get_arp"

    rx_arp = re.compile(
        r"^\s*(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+\S+\s+(?P<interface>\S+)\s*\n", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        v = self.cli("show arp")
        r.extend(match.groupdict() for match in self.rx_arp.finditer(v))
        return cast("list[GetARPItem]", r)
