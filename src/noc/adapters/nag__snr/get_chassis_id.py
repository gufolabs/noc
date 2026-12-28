# ---------------------------------------------------------------------
# NAG.SNR.get_chassis_id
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

from .profile import NAGSNRProfile


class Script(BaseGetChassisID[NAGSNRProfile]):
    name = "NAG.SNR.get_chassis_id"
    always_prefer = "S"

    rx_mac = re.compile(r"^\s+\S+\s+mac\s+(\S+)\s*\n", re.MULTILINE | re.IGNORECASE)
    rx_mac2 = re.compile(r"^MAC address\s+: (?P<mac>\S+)", re.MULTILINE)

    SNMP_GET_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress", 1]]}

    def execute_cli(self, **kwargs: Any):
        if self.is_foxgate_cli:
            macs = sorted(self.rx_mac2.findall(self.cli("show ip", cached=True)))
        else:
            macs = sorted(self.rx_mac.findall(self.cli("show version", cached=True)))
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
