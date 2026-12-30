# ---------------------------------------------------------------------
# Upvel.UP.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import UpvelUPProfile


class Script(BaseGetVlans[UpvelUPProfile]):
    name = "Upvel.UP.get_vlans"

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("show vlan")
        t = parse_table(v, allow_wrap=True)
        for i in t:
            vlan_id = int(i[0])
            if vlan_id == 1:
                continue
            name = i[1]
            if name:
                r.append({"vlan_id": vlan_id, "name": name})
            else:
                r.append({"vlan_id": vlan_id})
        return cast("list[GetVlansItem]", r)
