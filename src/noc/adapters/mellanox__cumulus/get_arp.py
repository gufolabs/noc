# ---------------------------------------------------------------------
# Mellanox.Cumulus.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import MellanoxCumulusProfile


class Script(BaseGetARP[MellanoxCumulusProfile]):
    name = "Mellanox.Cumulus.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>\S+)\s+ether\s+(?P<mac>\S+)\s+\S+\s+(?P<interface>\S+)\s*\n", re.MULTILINE
    )

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        v = self.cli("arp -n")
        r.extend(match.groupdict() for match in self.rx_line.finditer(v))
        return cast("list[GetARPItem]", r)
