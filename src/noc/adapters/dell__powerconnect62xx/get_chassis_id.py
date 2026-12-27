# ---------------------------------------------------------------------
# Dell.Powerconnect62xx.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import DellPowerconnect62xxProfile


class Script(BaseGetChassisID[DellPowerconnect62xxProfile]):
    name = "Dell.Powerconnect62xx.get_chassis_id"
    cache = True
    rx_mac = re.compile(r"Burned In MAC Address\.+ (?P<id>\S+)", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        match = self.ensure_search(self.rx_mac, self.cli("show tech-support", cached=True))
        mac = match.group("id")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
