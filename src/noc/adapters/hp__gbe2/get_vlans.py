# ---------------------------------------------------------------------
# HP.GbE2.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import HPGbE2Profile

rx_vlan_line = re.compile(r"^(?P<vlan_id>\d{1,4})\s+(?P<name>\S+)\s")


class Script(BaseGetVlans[HPGbE2Profile]):
    name = "HP.GbE2.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = cast("list[GetVlansItem]", self.cli("/i/l2/vlan", list_re=rx_vlan_line))
        self.cli("/")
        return r
