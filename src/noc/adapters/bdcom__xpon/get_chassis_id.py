# ---------------------------------------------------------------------
# BDCOM.xPON.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import BDCOMxPONProfile


class Script(BaseGetChassisID[BDCOMxPONProfile]):
    name = "BDCOM.xPON.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^Base ethernet MAC Address:\s+(?P<mac>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any):
        v = self.cli("show version", cached=True)
        match = self.rx_mac.search(v)
        if match:
            mac = match.group("mac")
            return {"first_chassis_mac": mac, "last_chassis_mac": mac}
        raise self.NotSupportedError
