# ---------------------------------------------------------------------
# NSCComm.LPOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib

from .profile import NSCCommLPOSProfile


class Script(BaseGetChassisID[NSCCommLPOSProfile]):
    name = "NSCComm.LPOS.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^Physical Address\s+: (?P<mac>\S+)", re.MULTILINE)

    SNMP_GET_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress", 1]]}

    def execute_cli(self, **kwargs):
        if self.is_sprinter:
            raise NotImplementedError
        v = self.cli("stats", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        mac = match.group("mac")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
