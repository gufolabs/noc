# ---------------------------------------------------------------------
# Extreme.ISW.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import ExtremeISWProfile

rx_mac = re.compile(r"^MAC Address\s+:\s+(?P<mac>\S+)$", re.MULTILINE)


class Script(BaseGetChassisID[ExtremeISWProfile]):
    name = "Extreme.ISW.get_chassis_id"

    def execute_cli(self, **kwargs: Any):
        # Fallback to CLI
        match = rx_mac.search(self.cli("show version", cached=True))
        if match:
            mac = match.group("mac").lower()
            return {"first_chassis_mac": mac, "last_chassis_mac": mac}

        raise self.NotSupportedError
