# ---------------------------------------------------------------------
# Mellanox.Cumulus.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table
from noc.core.validators import is_vlan

from .profile import MellanoxCumulusProfile


class Script(BaseGetVlans[MellanoxCumulusProfile]):
    name = "Mellanox.Cumulus.get_vlans"

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        a = []
        v = self.cli("net show bridge vlan", cached=True)
        for i in parse_table(v):
            if is_vlan(i[1]) and int(i[1]) not in a:
                a.append(int(i[1]))
        return cast("list[GetVlansItem]", [{"vlan_id": int(i)} for i in a])
