# ---------------------------------------------------------------------
# NAG.SNR_eNOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib

from .profile import NAGSNReNOSProfile


class Script(BaseGetChassisID[NAGSNReNOSProfile]):
    name = "NAG.SNR_eNOS.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^\S+\s+mac\s+(\S+)\s*\n", re.MULTILINE | re.IGNORECASE)

    SNMP_GET_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress", 1]]}

    def execute_cli(self, **kwargs: Any):
        macs = sorted(self.rx_mac.findall(self.cli("show version", cached=True)))
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
