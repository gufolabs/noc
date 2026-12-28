# ---------------------------------------------------------------------
# AlliedTelesis.AT9400.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import AlliedTelesisAT9400Profile


class Script(BaseGetChassisID[AlliedTelesisAT9400Profile]):
    name = "AlliedTelesis.AT9400.get_chassis_id"
    cache = True
    rx_ver = re.compile(r"^MAC Address \.+ (?P<id>\S+)", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        match = self.ensure_search(self.rx_ver, self.cli("show system", cached=True))
        mac = match.group("id")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
