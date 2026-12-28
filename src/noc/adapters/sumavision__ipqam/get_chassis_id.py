# ---------------------------------------------------------------------
# Sumavision.IPQAM.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import SumavisionIPQAMProfile


class Script(BaseGetChassisID[SumavisionIPQAMProfile]):
    name = "Sumavision.IPQAM.get_chassis_id"
    cache = True

    def execute_snmp(self, **kwargs: Any):
        macs = [self.snmp.get("1.3.6.1.4.1.32285.2.2.10.2.2.1.1.4.0")]
        for oid, v in self.snmp.getnext("1.3.6.1.4.1.32285.2.2.10.3008.4.2.1.7"):
            macs.append(v)
        if macs:
            return [
                {"first_chassis_mac": f, "last_chassis_mac": t}
                for f, t in self.macs_to_ranges(macs)
            ]
