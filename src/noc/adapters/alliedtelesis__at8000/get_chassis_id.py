# ---------------------------------------------------------------------
# AlliedTelesis.AT8000.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import AlliedTelesisAT8000Profile


class Script(BaseGetChassisID[AlliedTelesisAT8000Profile]):
    name = "AlliedTelesis.AT8000.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^\s*MAC Address\s*\.+ (?P<mac>\S+)", re.MULTILINE)

    def execute_cli(self):
        v = self.cli("show switch", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
