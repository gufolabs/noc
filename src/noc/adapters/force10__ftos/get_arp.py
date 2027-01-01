# ---------------------------------------------------------------------
# Force10.FTOS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import Force10FTOSProfile

rx_line = re.compile(r"^Internet\s+(?P<ip>\S+)\s+\d+\s+(?P<mac>\S+)\s+(?P<interface>\S+\s+\S+)")


class Script(BaseGetARP[Force10FTOSProfile]):
    name = "Force10.FTOS.get_arp"

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        return cast("list[GetARPItem]", self.cli("show arp", list_re=rx_line))
