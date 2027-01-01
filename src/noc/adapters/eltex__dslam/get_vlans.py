# ---------------------------------------------------------------------
# Eltex.DSLAM.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import EltexDSLAMProfile


class Script(BaseGetVlans[EltexDSLAMProfile]):
    name = "Eltex.DSLAM.get_vlans"
    cache = True

    rx_vlan = re.compile(r"^(?P<vlan_id>\d+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        try:
            cmd = self.cli("switch show vlan table all", cached=True)
        except self.CLISyntaxError:
            cmd = self.cli("switch show vlan all")
        r.extend({"vlan_id": match.group("vlan_id")} for match in self.rx_vlan.finditer(cmd))
        return cast("list[GetVlansItem]", r)
