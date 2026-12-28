# ---------------------------------------------------------------------
# UTST.ONU.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import UTSTONUProfile


class Script(BaseGetChassisID[UTSTONUProfile]):
    name = "UTST.ONU.get_chassis_id"
    cache = True

    rx_mac1 = re.compile(r"^(?P<mac>\S+)\s+\d+\s+(dynamic|static)\s+cpu", re.MULTILINE)
    rx_mac2 = re.compile(r"^\s+Ethernet address is\s(?P<mac>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any):
        if self.is_platform_onu208:
            cmd = self.cli("show mac")
            match = self.ensure_search(self.rx_mac1, cmd)
            fmac = match.group("mac")
            lmac = match.group("mac")
            return [{"first_chassis_mac": fmac, "last_chassis_mac": lmac}]
        cmd = self.cli("show interface")
        macs = sorted(self.rx_mac2.findall(cmd))
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
