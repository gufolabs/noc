# ---------------------------------------------------------------------
# Qtech.QSW2800.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import QtechQSW2800Profile


class Script(BaseGetVlans[QtechQSW2800Profile]):
    name = "Qtech.QSW2800.get_vlans"

    rx_vlan = re.compile(r"^(?P<vlanid>\d+)\s+(?P<name>\S+)\s+.+", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        for match in self.rx_vlan.finditer(self.cli("show vlan")):
            vlan_id = int(match.group("vlanid"))
            name = match.group("name")
            r.append({"vlan_id": vlan_id, "name": name})
        return cast("list[GetVlansItem]", r)
