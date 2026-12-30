# ---------------------------------------------------------------------
# ZTE.ZXDSL98xx.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import ZTEZXDSL98xxProfile


class Script(BaseGetARP[ZTEZXDSL98xxProfile]):
    name = "ZTE.ZXDSL98xx.get_arp"

    rx_line = re.compile(
        r"^\s*(?P<ip>\d+\S+\d+)\s+(?P<mac>([0-9A-F]{2}-){5}[0-9A-F]{2})\s+", re.MULTILINE
    )

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        v = self.cli("show arp")
        r.extend(
            {"ip": match.group("ip"), "mac": match.group("mac")}
            for match in self.rx_line.finditer(v)
        )
        return cast("list[GetARPItem]", r)
