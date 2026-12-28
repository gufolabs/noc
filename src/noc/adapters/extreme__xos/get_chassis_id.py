# ---------------------------------------------------------------------
# Extreme.XOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import ExtremeXOSProfile

rx_mac = re.compile(r"^System MAC:\s+(?P<mac>\S+)$", re.MULTILINE)


class Script(BaseGetChassisID[ExtremeXOSProfile]):
    name = "Extreme.XOS.get_chassis_id"
    cache = True

    def execute(self, **kwargs: Any):
        # Fallback to CLI
        match = rx_mac.search(self.cli("show switch", cached=True))
        if match:
            mac = match.group("mac").lower()
            return {"first_chassis_mac": mac, "last_chassis_mac": mac}

        raise self.NotSupportedError
