# ---------------------------------------------------------------------
# BDCOM.IOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import BDCOMIOSProfile


class Script(BaseGetVlans[BDCOMIOSProfile]):
    name = "BDCOM.IOS.get_vlans"
    cache = True

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        c = self.cli("show vlan", cached=True)
        r.extend(
            {"vlan_id": i[0], "name": i[2]}
            for i in parse_table(c, allow_wrap=True, n_row_delim=",")
        )
        return cast("list[GetVlansItem]", r)
