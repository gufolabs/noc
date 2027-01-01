# ---------------------------------------------------------------------
# ZTE.ZXDSL98xx.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import ZTEZXDSL98xxProfile


class Script(BaseGetVlans[ZTEZXDSL98xxProfile]):
    name = "ZTE.ZXDSL98xx.get_vlans"

    rx_vlan = re.compile(r"^\s+(?P<vlans>\d+\S*\d*)\s*\n", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("show vlan")
        match = self.ensure_search(self.rx_vlan, v)
        vlans = self.expand_rangelist(match.group("vlans"))
        r.extend({"vlan_id": int(i)} for i in vlans)
        return cast("list[GetVlansItem]", r)
