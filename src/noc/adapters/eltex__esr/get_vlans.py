# ---------------------------------------------------------------------
# Eltex.ESR.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import EltexESRProfile


class Script(BaseGetVlans[EltexESRProfile]):
    name = "Eltex.ESR.get_vlans"
    cache = True

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        c = self.cli("show vlan", cached=True)
        for vlan_id, name, tagged, untagged in parse_table(c):
            r.append({"vlan_id": vlan_id, "name": name})
        return cast("list[GetVlansItem]", r)
