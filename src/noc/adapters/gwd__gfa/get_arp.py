# ---------------------------------------------------------------------
# GWD.GFA.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import GWDGFAProfile


class Script(BaseGetARP[GWDGFAProfile]):
    name = "GWD.GFA.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+\d+\s+\S+\s+\d+\s+(?P<interface>\S+)\s*\n", re.MULTILINE
    )

    def execute_cli(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        v = self.cli("show arp")
        r.extend(match.groupdict() for match in self.rx_line.finditer(v))
        return cast("list[GetARPItem]", r)
