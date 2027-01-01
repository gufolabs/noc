# ----------------------------------------------------------------------
# Alcatel.OS62xx.get_vlans
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import AlcatelOS62xxProfile


class Script(BaseGetVlans[AlcatelOS62xxProfile]):
    name = "Alcatel.OS62xx.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("show vlan")
        return cast(
            "list[GetVlansItem]",
            [{"vlan_id": int(v[0]), "name": v[1]} for v in parse_table(vlans, allow_wrap=True)],
        )
