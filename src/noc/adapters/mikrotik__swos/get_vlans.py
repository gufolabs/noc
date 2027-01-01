# ---------------------------------------------------------------------
# MikroTik.SwOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import MikroTikSwOSProfile


class Script(BaseGetVlans[MikroTikSwOSProfile]):
    name = "MikroTik.SwOS.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.profile.parseBrokenJson(self.http.get("/vlan.b", cached=True, eof_mark=b"}"))
        return cast("list[GetVlansItem]", [{"vlan_id": int(vlan["vid"], 16)} for vlan in vlans])
