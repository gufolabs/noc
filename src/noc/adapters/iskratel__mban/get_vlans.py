# ---------------------------------------------------------------------
# Iskratel.MBAN.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import IskratelMBANProfile


class Script(BaseGetVlans[IskratelMBANProfile]):
    name = "Iskratel.MBAN.get_vlans"
    cache = True

    rx_vlan = re.compile(r"^\s+(?P<id>\d+)\s+(?P<name>.+)?\s+\d+\s*\n", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        c = self.cli("show vlan", cached=True)
        for match in self.rx_vlan.finditer(c):
            if match.group("id") == "1":
                continue
            d = {}
            d["vlan_id"] = int(match.group("id"))
            if match.group("name"):
                d["name"] = match.group("name").strip()
            r.append(d)
        return cast("list[GetVlansItem]", r)
