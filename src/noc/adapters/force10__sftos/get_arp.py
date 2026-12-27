# ---------------------------------------------------------------------
# Force10.SFTOS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem
from noc.core.text import parse_table

from .profile import Force10SFTOSProfile


class Script(BaseGetARP[Force10SFTOSProfile]):
    name = "Force10.SFTOS.get_arp"

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        return [
            {"ip": x[0], "mac": x[1], "interface": x[2]} for x in parse_table(self.cli("show arp"))
        ]
