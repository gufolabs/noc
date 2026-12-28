# ---------------------------------------------------------------------
# Arista.EOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import AristaEOSProfile


class Script(BaseGetVlans[AristaEOSProfile]):
    name = "Arista.EOS.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        return [{"vlan_id": x[0], "name": x[1]} for x in parse_table(self.cli("show vlan")) if x[0]]
