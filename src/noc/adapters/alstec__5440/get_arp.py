# ---------------------------------------------------------------------
# Alstec.5440.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import Alstec5440Profile


class Script(BaseGetARP[Alstec5440Profile]):
    name = "Alstec.5440.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+0x1\s+0x\d+\s+"
        r"(?P<mac>\S+)\s+\S+\s+(?P<interfaces>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        return cast(
            "list[GetARPItem]",
            [match.groupdict() for match in self.rx_line.finditer(self.cli("arp show"))],
        )
