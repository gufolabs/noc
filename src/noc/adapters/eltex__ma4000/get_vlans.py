# ---------------------------------------------------------------------
# Eltex.MA4000.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import EltexMA4000Profile


class Script(BaseGetVlans[EltexMA4000Profile]):
    name = "Eltex.MA4000.get_vlans"

    rx_vlan = re.compile(r"^(?P<vlan_id>\d+)\s+(?P<name>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        return cast(
            "list[GetVlansItem]",
            [match.groupdict() for match in self.rx_vlan.finditer(self.cli("show vlan 1-4094"))],
        )
