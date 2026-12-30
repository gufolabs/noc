# ---------------------------------------------------------------------
# Eltex.LTP.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import EltexLTPProfile


class Script(BaseGetARP[EltexLTPProfile]):
    name = "Eltex.LTP.get_arp"

    rx_line = re.compile(
        r"^\s*\d+\s+(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+(?P<interface>\S+ \d+)\s+", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        with self.profile.switch(self):
            arp = self.cli("show ip arp table")
            r.extend(match.groupdict() for match in self.rx_line.finditer(arp))
        return cast("list[GetARPItem]", r)
