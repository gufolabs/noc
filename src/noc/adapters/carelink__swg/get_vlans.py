# ---------------------------------------------------------------------
# Carelink.SWG.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table
from noc.core.validators import is_int

from .profile import CarelinkSWGProfile


class Script(BaseGetVlans[CarelinkSWGProfile]):
    name = "Carelink.SWG.get_vlans"
    cache = True

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        for v in parse_table(self.cli("show vlan", cached=True), max_width=80):
            if not is_int(v[0]):
                continue
            r.append({"vlan_id": v[0], "name": v[1]})
        return cast("list[GetVlansItem]", r)
