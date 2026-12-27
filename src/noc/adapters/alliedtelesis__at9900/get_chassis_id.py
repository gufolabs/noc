# ---------------------------------------------------------------------
# AlliedTelesis.AT9900.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import AlliedTelesisAT9900Profile


class Script(BaseGetChassisID[AlliedTelesisAT9900Profile]):
    name = "AlliedTelesis.AT9900.get_chassis_id"
    cache = True
    rx_ver = re.compile(r" Switch Address \.+ (?P<id>\S+)", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        match = self.ensure_search(self.rx_ver, self.cli("show switch", cached=True))
        first_mac = match.group("id")
        last_mac = first_mac
        return {"first_chassis_mac": first_mac, "last_chassis_mac": last_mac}
