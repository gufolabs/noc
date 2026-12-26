# ---------------------------------------------------------------------
# Supertel.K2X.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib

from .profile import SupertelK2XProfile


class Script(BaseGetChassisID[SupertelK2XProfile]):
    name = "Supertel.K2X.get_chassis_id"
    cache = True

    SNMP_GETNEXT_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress"]]}

    rx_mac = re.compile(r"^System MAC Address:\s+(?P<mac>\S+)$", re.MULTILINE)

    def execute_cli(self, **kwargs):
        # Fallback to CLI
        match = self.ensure_search(self.rx_mac, self.cli("show system", cached=True))
        mac = match.group("mac")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
