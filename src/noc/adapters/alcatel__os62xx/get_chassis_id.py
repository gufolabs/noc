# ----------------------------------------------------------------------
# Alcatel.OS62xx.get_chassis_id
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import AlcatelOS62xxProfile


class Script(BaseGetChassisID[AlcatelOS62xxProfile]):
    name = "Alcatel.OS62xx.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^System MAC Address:\s+(?P<mac>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any):
        v = self.cli("show system", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
