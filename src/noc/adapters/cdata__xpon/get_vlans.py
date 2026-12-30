# ---------------------------------------------------------------------
# CData.xPON.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import CDataxPONProfile


class Script(BaseGetVlans[CDataxPONProfile]):
    name = "CData.xPON.get_vlans"

    rx_vlan = re.compile(
        r"^\s*Vlan-ID: (?P<vlan_id>\d+)\s+Vlan-Name: (?P<vlan_name>.+?)\s*\n", re.MULTILINE
    )

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        with self.configure():
            v = self.cli("show vlan all")
            r.extend(match.groupdict() for match in self.rx_vlan.finditer(v))
        return cast("list[GetVlansItem]", r)
