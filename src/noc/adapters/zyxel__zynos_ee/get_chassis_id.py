# ---------------------------------------------------------------------
# Zyxel.ZyNOS_EE.get_chassis_id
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

from .profile import ZyxelZyNOSEEProfile


class Script(BaseGetChassisID[ZyxelZyNOSEEProfile]):
    name = "Zyxel.ZyNOS_EE.get_chassis_id"
    cache = True

    rx_ver = re.compile(
        r"^\sMAC Address\s:\s+(?P<id>\S+).", re.IGNORECASE | re.MULTILINE | re.DOTALL
    )

    def execute(self, **kwargs: Any):
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                mac = self.snmp.get("1.3.6.1.2.1.17.1.1.0", cached=True)
                return {"first_chassis_mac": mac, "last_chassis_mac": mac}

        # Fallback to CLI
        match = self.ensure_search(self.rx_ver, self.cli("sys mrd atsh", cached=True))
        mac = match.group("id")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
