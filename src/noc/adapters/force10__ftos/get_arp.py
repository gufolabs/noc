# ---------------------------------------------------------------------
# Force10.FTOS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetarp import BaseGetARP, GetARPItem

from .profile import Force10FTOSProfile

rx_line = re.compile(r"^Internet\s+(?P<ip>\S+)\s+\d+\s+(?P<mac>\S+)\s+(?P<interface>\S+\s+\S+)")


class Script(BaseGetARP[Force10FTOSProfile]):
    name = "Force10.FTOS.get_arp"

    def execute(self) -> list[GetARPItem]:
        return self.cli("show arp", list_re=rx_line)
