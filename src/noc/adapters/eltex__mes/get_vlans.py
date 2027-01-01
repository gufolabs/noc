# ---------------------------------------------------------------------
# Eltex.MES.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import EltexMESProfile


class Script(BaseGetVlans[EltexMESProfile]):
    name = "Eltex.MES.get_vlans"

    rx_vlan = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+(?P<name>.+?)\s+(\S+|)\s+\S+\s+\S+\s*$", re.MULTILINE
    )

    def execute_cli(self, **kwargs) -> list[GetVlansItem]:
        r = []
        for match in self.rx_vlan.finditer(self.cli("show vlan")):
            if match.group("name") != "-":
                r.append(match.groupdict())
            else:
                r.append({"vlan_id": int(match.group("vlan_id"))})
        return cast("list[GetVlansItem]", r)
