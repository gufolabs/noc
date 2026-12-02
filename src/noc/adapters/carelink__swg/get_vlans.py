# ---------------------------------------------------------------------
# Carelink.SWG.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetvlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table
from noc.core.validators import is_int

from .profile import CarelinkSWGProfile


class Script(BaseGetVlans[CarelinkSWGProfile]):
    name = "Carelink.SWG.get_vlans"
    cache = True

    def execute(self) -> list[GetVlansItem]:
        r = []
        for v in parse_table(self.cli("show vlan", cached=True), max_width=80):
            if not is_int(v[0]):
                continue
            r.append({"vlan_id": v[0], "name": v[1]})
        return r
