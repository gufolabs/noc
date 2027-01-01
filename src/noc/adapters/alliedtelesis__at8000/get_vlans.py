# ---------------------------------------------------------------------
# AlliedTelesis.AT8000.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import AlliedTelesisAT8000Profile


class Script(BaseGetVlans[AlliedTelesisAT8000Profile]):
    name = "AlliedTelesis.AT8000.get_vlans"

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("show vlan", cached=True)
        r.extend(
            {"vlan_id": match.group("vlan_id"), "name": match.group("name")}
            for match in self.profile.rx_vlan.finditer(v)
        )
        return cast("list[GetVlansItem]", r)
