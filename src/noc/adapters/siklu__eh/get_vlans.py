# ---------------------------------------------------------------------
# Siklu.EH.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import SikluEHProfile


class Script(BaseGetVlans[SikluEHProfile]):
    name = "Siklu.EH.get_vlans"
    rx_vlan = re.compile(r"^\s*\S+\s+(?P<vlanid>\d+)\s+\d+\s+\S+\s+\S+\s+\S+\s*\n", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        c = self.cli("show vlan\n")
        for match in self.rx_vlan.finditer(c):
            vlan_id = int(match.group("vlanid"))
            if vlan_id == 1:
                continue
            found = False
            for v in r:
                if v["vlan_id"] == vlan_id:
                    found = True
                    break
            if not found:
                r.append({"vlan_id": vlan_id})
        return cast("list[GetVlansItem]", r)
