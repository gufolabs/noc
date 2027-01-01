# ---------------------------------------------------------------------
# AlliedTelesis.AT8100.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# coded by azhur
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import AlliedTelesisAT8100Profile


class Script(BaseGetVlans[AlliedTelesisAT8100Profile]):
    name = "AlliedTelesis.AT8100.get_vlans"

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("show vlan brief", cached=True)
        t = parse_table(v, allow_wrap=True)
        r.extend({"vlan_id": int(i[0]), "name": i[1]} for i in t)
        return cast("list[GetVlansItem]", r)
