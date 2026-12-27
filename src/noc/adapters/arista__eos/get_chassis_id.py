# ---------------------------------------------------------------------
# Arista.EOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# python modules
# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import AristaEOSProfile


class Script(BaseGetChassisID[AristaEOSProfile]):
    name = "Arista.EOS.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"System MAC address:\s+(?P<mac>\S+)", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        v = self.cli("show version")
        match = self.ensure_search(self.rx_mac, v)
        mac = match.group("mac")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
