# ---------------------------------------------------------------------
# Alstec.24xx.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import Alstec24xxProfile


class Script(BaseGetVlans[Alstec24xxProfile]):
    name = "Alstec.24xx.get_vlans"

    rx_vlan = re.compile(
        r"^vlan database\s*\n"
        r"^vlan (?P<vlans>\S+)\s*\n"
        r"(vlan name \d \"\S+\"\s*\n)*"
        r"exit\s*\n",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        match = self.ensure_search(self.rx_vlan, self.scripts.get_config())
        r.extend({"vlan_id": vlan_id} for vlan_id in self.expand_rangelist(match.group("vlans")))
        return cast("list[GetVlansItem]", r)
