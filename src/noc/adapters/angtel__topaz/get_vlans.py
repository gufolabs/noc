# ---------------------------------------------------------------------
# Angtel.Topaz.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetvlans import BaseGetVlans, GetVlansItem

from .profile import AngtelTopazProfile


class Script(BaseGetVlans[AngtelTopazProfile]):
    name = "Angtel.Topaz.get_vlans"

    rx_vlan = re.compile(r"^\s*(?P<vlan_id>\d+)\s+(?P<name>\S+)", re.MULTILINE)

    def execute_cli(self) -> list[GetVlansItem]:
        return [match.groupdict() for match in self.rx_vlan.finditer(self.cli("show vlan"))]
