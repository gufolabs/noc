# ---------------------------------------------------------------------
# Eltex.LTE.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import EltexLTEProfile


class Script(BaseGetVlans[EltexLTEProfile]):
    name = "Eltex.LTE.get_vlans"

    rx_vlan = re.compile(r"^VLAN (?P<vlan_id>\d+)\s+\(name: (?P<name>\S+)\)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        with self.profile.switch(self):
            c = self.cli("show vlan", cached=True)
            r.extend(match.groupdict() for match in self.rx_vlan.finditer(c))
            if not r:
                t = parse_table(c, allow_wrap=True, footer="dummy footer")
                r.extend({"vlan_id": i[0], "name": i[1]} for i in t)
        return cast("list[GetVlansItem]", r)
