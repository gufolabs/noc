# ---------------------------------------------------------------------
# Force10.SFTOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetvlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import Force10SFTOSProfile


class Script(BaseGetVlans[Force10SFTOSProfile]):
    name = "Force10.SFTOS.get_vlans"

    def execute(self) -> list[GetVlansItem]:
        return [{"vlan_id": x[0], "name": x[1]} for x in parse_table(self.cli("show vlan brief"))]
