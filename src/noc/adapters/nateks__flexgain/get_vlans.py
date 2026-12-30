# ---------------------------------------------------------------------
# Nateks.FlexGain.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import NateksFlexGainProfile


class Script(BaseGetVlans[NateksFlexGainProfile]):
    name = "Nateks.FlexGain.get_vlans"

    rx_vlan = re.compile(r"^(?P<vlan_id>\d+)\s+", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        vlans = []
        for match in self.rx_vlan.finditer(self.cli("show vlan")):
            vlan_id = int(match.group("vlan_id"))
            if (vlan_id == 1) or (vlan_id in vlans):
                continue
            r.append({"vlan_id": int(match.group("vlan_id"))})
            vlans.append(vlan_id)
        return cast("list[GetVlansItem]", r)
