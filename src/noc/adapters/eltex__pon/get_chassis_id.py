# ---------------------------------------------------------------------
# Eltex.PON.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import EltexPONProfile


class Script(BaseGetChassisID[EltexPONProfile]):
    name = "Eltex.PON.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^\s+MAC address:\s+(?P<mac>\S+)$", re.MULTILINE)

    def execute(self, **kwargs: Any):
        # Try SNMP first
        """
        if self.has_snmp():
            try:
                mac = self.snmp.get("1.3.6.1.2.1.17.1.1.0", cached=True)
                return {
                    "first_chassis_mac": mac,
                    "last_chassis_mac": mac
                }
                return mac
            except TimeoutError:
                pass
        """

        # Fallback to CLI
        with self.profile.switch(self):
            mac = self.cli("show interfaces mac-address front-port 0\r", cached=True)
            match = self.ensure_search(self.rx_mac, mac)
            mac1 = match.group("mac")
            mac = self.cli("show interfaces mac-address pon-port 7\r", cached=True)
            match = self.ensure_search(self.rx_mac, mac)
            mac2 = match.group("mac")
        return {"first_chassis_mac": mac1, "last_chassis_mac": mac2}
