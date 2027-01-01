# ---------------------------------------------------------------------
# Huawei.MA5300.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import HuaweiMA5300Profile

# NOC Modules


class Script(BaseGetVlans[HuaweiMA5300Profile]):
    name = "Huawei.MA5300.get_vlans"
    cache = True

    rx_vlan = re.compile(
        r"Now, the following vlan exist\(s\):\s*\n\s*(?P<vlans>.+)", re.MULTILINE | re.DOTALL
    )

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        match = self.ensure_search(self.rx_vlan, self.cli("show vlan\n\n", cached=True))
        vlans = match.group("vlans").strip().replace("(default)", "")
        r.extend({"vlan_id": vlan_id} for vlan_id in self.expand_rangelist(vlans))
        return cast("list[GetVlansItem]", r)
