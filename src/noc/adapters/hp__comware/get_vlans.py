# ---------------------------------------------------------------------
# HP.Comware.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import HPComwareProfile


class Script(BaseGetVlans[HPComwareProfile]):
    name = "HP.Comware.get_vlans"

    def execute_cli(self, **kwargs) -> list[GetVlansItem]:
        vlans = self.strip_first_lines(self.cli("display vlan"), 2)
        vlans = vlans.replace("The following VLANs exist:\n", "")
        vlans = vlans.replace("(default)", "")
        vlans = vlans.replace("(reserved)", "")
        vlans = vlans.replace("\n", ",")
        vlans = self.expand_rangelist(vlans)
        r = []
        for v in vlans:
            if int(v) == 1:
                continue
            r.append({"vlan_id": int(v)})
        return cast("list[GetVlansItem]", r)
