# ---------------------------------------------------------------------
# NSCComm.LPOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import NSCCommLPOSProfile


class Script(BaseGetVlans[NSCCommLPOSProfile]):
    name = "NSCComm.LPOS.get_vlans"
    cache = True

    rx_vlan = re.compile(r"^\s*(?P<vlan_id>\d+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("vlan", cached=True)
        for match in self.rx_vlan.finditer(v):
            vid = int(match.group("vlan_id"))
            if vid == 1:
                continue
            r.append({"vlan_id": vid})
        return cast("list[GetVlansItem]", r)
