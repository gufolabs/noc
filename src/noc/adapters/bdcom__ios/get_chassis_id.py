# ---------------------------------------------------------------------
# BDCOM.IOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import BDCOMIOSProfile


class Script(BaseGetChassisID[BDCOMIOSProfile]):
    name = "BDCOM.IOS.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"Base ethernet MAC Address: (?P<mac>\S+)")

    def execute(self, **kwargs: Any):
        match = self.ensure_search(self.rx_mac, self.cli("show version", cached=True))
        mac = match.group("mac")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
