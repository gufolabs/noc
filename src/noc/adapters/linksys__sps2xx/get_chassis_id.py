# ---------------------------------------------------------------------
# Linksys.SPS2xx.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import LinksysSPS2xxProfile


class Script(BaseGetChassisID[LinksysSPS2xxProfile]):
    name = "Linksys.SPS2xx.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^System MAC Address:\s+(?P<mac>\S+)$", re.MULTILINE)

    def execute(self, **kwargs: Any):
        # BUG http://bt.nocproject.org/browse/NOC-36
        # Try snmp first
        if self.has_snmp():
            with suppress(TimeoutError):
                mac = self.snmp.get("1.3.6.1.2.1.17.1.1.0", cached=True)
                return {"first_chassis_mac": mac, "last_chassis_mac": mac}

        # Fallback to CLI
        match = self.ensure_search(self.rx_mac, self.cli("show system", cached=True))
        mac = match.group("mac")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
