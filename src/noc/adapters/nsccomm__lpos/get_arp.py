# ----------------------------------------------------------------------
# NSCComm.LPOS.get_arp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import NSCCommLPOSProfile


class Script(BaseGetARP[NSCCommLPOSProfile]):
    name = "NSCComm.LPOS.get_arp"
    cache = True

    rx_line = re.compile(
        r"^\s*(?P<interface>\d+)\s+(?P<ip>\d+\S+\d+)\s+(?P<mac>\S+)\s+\d+\s*\n", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        v = self.cli("arp")
        r.extend(match.groupdict() for match in self.rx_line.finditer(v))
        return cast("list[GetARPItem]", r)
