# ---------------------------------------------------------------------
# Alstec.7200.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import Alstec7200Profile


class Script(BaseGetVlans[Alstec7200Profile]):
    name = "Alstec.7200.get_vlans"

    rx_vlan = re.compile(
        r"^(?P<vlan_id>\d+)\s*(?P<name>\S+)?\s*(Static|Dynamic)\s*\n", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        for match in self.rx_vlan.finditer(self.cli("show vlan")):
            if match.group("name"):
                r.append(match.groupdict())
            else:
                r.append({"vlan_id": match.group("vlan_id")})
        return cast("list[GetVlansItem]", r)
