# ---------------------------------------------------------------------
# Qtech.QSW2500.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import QtechQSW2500Profile


class Script(BaseGetVlans[QtechQSW2500Profile]):
    name = "Qtech.QSW2500.get_vlans"

    rx_vlan = re.compile(r"^\s*(?P<vlanid>\d+)\s+", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("show vlan")
        r.extend({"vlan_id": int(match.group("vlanid"))} for match in self.rx_vlan.finditer(v))
        return cast("list[GetVlansItem]", r)
