# ---------------------------------------------------------------------
# Ruckus.ZoneDirector.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import RuckusZoneDirectorProfile


class Script(BaseGetChassisID[RuckusZoneDirectorProfile]):
    name = "Ruckus.ZoneDirector.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"\s*MAC\sAddress=\s+(?P<id>\S+).+\n", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        v = self.cli("show sysinfo")
        match = self.ensure_search(self.rx_mac, v)
        base = match.group("id")
        return [{"first_chassis_mac": base, "last_chassis_mac": base}]
