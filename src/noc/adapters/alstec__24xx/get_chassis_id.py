# ---------------------------------------------------------------------
# Alstec.24xx.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.snmp.error import SNMPError

from .profile import Alstec24xxProfile


class Script(BaseGetChassisID[Alstec24xxProfile]):
    name = "Alstec.24xx.get_chassis_id"
    cache = True

    rx_mac = re.compile(
        r"^\s*(MAC Address|Burned In MAC Address)\s*\.+ (?P<mac>\S+)\s*.+", re.MULTILINE
    )

    def execute_snmp(self, **kwargs):
        try:
            mac = self.snmp.get("1.3.6.1.4.1.27142.1.1.1.1.1.9.0")
            return {"first_chassis_mac": mac, "last_chassis_mac": mac}
        except SNMPError as e:
            raise NotImplementedError from e

    def execute_cli(self, **kwargs):
        match = self.ensure_search(self.rx_mac, self.cli("show network", cached=True))
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
