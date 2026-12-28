# ---------------------------------------------------------------------
# Zyxel.ZyNOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import ZyxelZyNOSProfile


class Script(BaseGetChassisID[ZyxelZyNOSProfile]):
    name = "Zyxel.ZyNOS.get_chassis_id"
    cache = True

    rx_chassis_id = re.compile(r"Ethernet Address\s+:\s*(?P<id>\S+)", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        v = self.cli("show system-information")
        match = self.ensure_search(self.rx_chassis_id, v)
        mac = match.group("id")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
