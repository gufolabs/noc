# ---------------------------------------------------------------------
# Iskratel.VOIP.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetarp import BaseGetARP, GetARPItem

from .profile import IskratelVOIPProfile


class Script(BaseGetARP[IskratelVOIPProfile]):
    name = "Iskratel.VOIP.get_arp"

    rx_line = re.compile(r"^(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<mac>\S+)\s+\S+\s*\n", re.MULTILINE)

    def execute(self) -> list[GetARPItem]:
        return [match.groupdict() for match in self.rx_line.finditer(self.cli("show arp"))]
