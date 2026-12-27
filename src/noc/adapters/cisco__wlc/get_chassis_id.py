# ---------------------------------------------------------------------
# Cisco.WLC.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import CiscoWLCProfile


class Script(BaseGetChassisID[CiscoWLCProfile]):
    name = "Cisco.WLC.get_chassis_id"
    cache = True

    rx_wlc5508 = re.compile(r"^Burned-in MAC Address\.*\s(?P<id>\S+)", re.IGNORECASE | re.MULTILINE)

    def execute_wlc5508(self):
        """
        Cisco WLC 5508
        """
        v = self.cli("show sysinfo")
        match = self.ensure_search(self.rx_wlc5508, v)
        base = match.group("id")
        return [{"first_chassis_mac": base, "last_chassis_mac": base}]

    def execute_cli(self, **kwargs: Any):
        if self.is_platform_5508:
            return self.execute_wlc5508()
        raise self.NotSupportedError
