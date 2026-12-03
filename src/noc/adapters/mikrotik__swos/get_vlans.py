# ---------------------------------------------------------------------
# MikroTik.SwOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetvlans import BaseGetVlans, GetVlansItem

from .profile import MikroTikSwOSProfile


class Script(BaseGetVlans[MikroTikSwOSProfile]):
    name = "MikroTik.SwOS.get_vlans"

    def execute(self) -> list[GetVlansItem]:
        vlans = self.profile.parseBrokenJson(self.http.get("/vlan.b", cached=True, eof_mark=b"}"))
        return [{"vlan_id": int(vlan["vid"], 16)} for vlan in vlans]
