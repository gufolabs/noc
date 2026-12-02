# ---------------------------------------------------------------------
# BDCOM.xPON.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetvlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import BDCOMxPONProfile


class Script(BaseGetVlans[BDCOMxPONProfile]):
    name = "BDCOM.xPON.get_vlans"
    cache = True

    def execute_cli(self) -> list[GetVlansItem]:
        r = []
        c = self.cli("show vlan", cached=True)
        r.extend(
            {"vlan_id": i[0], "name": i[2]}
            for i in parse_table(c, allow_wrap=True, n_row_delim=",")
        )
        return r
