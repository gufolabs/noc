# ---------------------------------------------------------------------
# Symbol.AP.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetarp import BaseGetARP, GetARPItem

from .profile import SymbolAPProfile


class Script(BaseGetARP[SymbolAPProfile]):
    name = "Symbol.AP.get_arp"

    rx_line = re.compile(
        r"^\s+(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+(?P<interface>vlan\d+)\s*",
        re.MULTILINE,
    )

    def execute_cli(self, vrf=None) -> list[GetARPItem]:
        r = []
        c = self.cli("show ip arp")
        r.extend(match.groupdict() for match in self.rx_line.finditer(c))
        return r
