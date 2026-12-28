# ----------------------------------------------------------------------
# Alcatel.AOS.get_chassis_id
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import AlcatelAOSProfile


class Script(BaseGetChassisID[AlcatelAOSProfile]):
    name = "Alcatel.AOS.get_chassis_id"
    cache = True

    rx_id = re.compile(r"MAC Address:\s+(?P<id>.*),", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        result = []
        v = self.cli("show CHASSIS")
        result.extend(
            {"first_chassis_mac": match, "last_chassis_mac": match}
            for match in self.rx_id.findall(v)
        )

        return result
