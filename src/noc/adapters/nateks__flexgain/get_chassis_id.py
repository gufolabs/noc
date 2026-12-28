# ---------------------------------------------------------------------
# Nateks.FlexGain.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import NateksFlexGainProfile


class Script(BaseGetChassisID[NateksFlexGainProfile]):
    name = "Nateks.FlexGain.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"MAC Address\s+:\s*(?P<mac>\S+)")

    def execute(self, **kwargs: Any):
        v = self.cli("show system information", cached=True)
        macs = sorted(self.rx_mac.findall(v))
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
