# ---------------------------------------------------------------------
# InfiNet.WANFlexX.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import InfiNetWANFlexXProfile


class Script(BaseGetChassisID[InfiNetWANFlexXProfile]):
    name = "InfiNet.WANFlexX.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"PortID:       \|\s*(?P<mac>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any):
        match = self.ensure_search(self.rx_mac, self.cli("lldp local\n"))
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
