# ---------------------------------------------------------------------
# Siklu.EH.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import SikluEHProfile


class Script(BaseGetChassisID[SikluEHProfile]):
    name = "Siklu.EH.get_chassis_id"
    cache = True

    rx_id = re.compile(r"^eth \S+ mac-addr\s+:\s*(\S+)\s*$", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        v = self.cli("show eth all")
        macs = self.rx_id.findall(v)
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
