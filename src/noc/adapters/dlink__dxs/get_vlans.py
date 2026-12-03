# ---------------------------------------------------------------------
# DLink.DxS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetvlans import BaseGetVlans, GetVlansItem

from .profile import DLinkDxSProfile


class Script(BaseGetVlans[DLinkDxSProfile]):
    name = "DLink.DxS.get_vlans"

    def execute_cli(self) -> list[GetVlansItem]:
        r = []
        vlans = self.profile.get_vlans(self)
        for v in vlans:
            if v["vlan_name"]:
                r.append({"vlan_id": v["vlan_id"], "name": v["vlan_name"]})
            else:
                r.append({"vlan_id": v["vlan_id"]})
        return r
