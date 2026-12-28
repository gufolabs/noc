# ---------------------------------------------------------------------
# ZTE.ZXDSL98xx.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import ZTEZXDSL98xxProfile


class Script(BaseGetChassisID[ZTEZXDSL98xxProfile]):
    name = "ZTE.ZXDSL98xx.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"MAC address\s+: ((?:[0-9A-F]{2}[:\-]){5}[0-9A-F]{2})")

    def execute_cli(self, **kwargs: Any):
        macs = sorted(self.rx_mac.findall(self.cli("show mac")))
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
