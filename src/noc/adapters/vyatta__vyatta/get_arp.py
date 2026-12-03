# ---------------------------------------------------------------------
# Vyatta.Vyatta.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetarp import BaseGetARP, GetARPItem

from .profile import VyattaVyattaProfile


class Script(BaseGetARP[VyattaVyattaProfile]):
    name = "Vyatta.Vyatta.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>\d+\.\d+\.\d+\.\d+)\s+\S+\s+"
        r"(?P<mac>[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2})\s+\S+\s+"
        r"(?P<interface>\S+)$"
    )

    def execute(self) -> list[GetARPItem]:
        return self.cli("show arp", list_re=self.rx_line)
