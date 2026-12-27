# ---------------------------------------------------------------------
# NSN.hiX56xx.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import NSNhiX56xxProfile


class Script(BaseGetChassisID[NSNhiX56xxProfile]):
    name = "NSN.hiX56xx.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^\s+[0-9a-f]+\.(?P<mac>[0-9a-f]{12})", re.MULTILINE)

    def execute(self, **kwargs: Any):
        v = self.cli("show stp")
        match = self.ensure_search(self.rx_mac, v)
        mac = match.group("mac")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
