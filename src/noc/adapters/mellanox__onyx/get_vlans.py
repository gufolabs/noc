# ---------------------------------------------------------------------
# Mellanox.Onyx.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import MellanoxOnyxProfile


class Script(BaseGetVlans[MellanoxOnyxProfile]):
    name = "Mellanox.Onyx.get_vlans"

    rx_vlan = re.compile(r"^(?P<vlan_id>\d+)\s+(?P<name>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("show vlan")
        r.extend(match.groupdict() for match in self.rx_vlan.finditer(v))
        return cast("list[GetVlansItem]", r)
