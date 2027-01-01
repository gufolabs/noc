# ---------------------------------------------------------------------
# Qtech.QOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import QtechQOSProfile


class Script(BaseGetVlans[QtechQOSProfile]):
    name = "Qtech.QOS.get_vlans"

    rx_vlan = re.compile(r"^(?P<vlanid>\d+)\s+", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        return cast(
            "list[GetVlansItem]",
            [
                {"vlan_id": int(match.group("vlanid"))}
                for match in self.rx_vlan.finditer(self.cli("show vlan"))
            ],
        )
