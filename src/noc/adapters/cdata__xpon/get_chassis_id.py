# ---------------------------------------------------------------------
# CData.xPON.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import CDataxPONProfile


class Script(BaseGetChassisID[CDataxPONProfile]):
    name = "CData.xPON.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^\s+Device MAC address\s+: (?P<mac>\S+)\n", re.MULTILINE)

    def execute_cli(self, **kwargs: Any):
        v = self.cli("show device", cached=True)
        match = self.rx_mac.search(v)
        if match:
            mac = match.group("mac")
            return {"first_chassis_mac": mac, "last_chassis_mac": mac}
        raise self.NotSupportedError
