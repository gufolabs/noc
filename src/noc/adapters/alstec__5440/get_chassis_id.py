# ---------------------------------------------------------------------
# Alstec.5440.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import Alstec5440Profile


class Script(BaseGetChassisID[Alstec5440Profile]):
    name = "Alstec.5440.get_chassis_id"
    cache = True

    rx_mac = re.compile(
        r"^\s+\d+\s+([0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:"
        r"[0-9a-f]{2}:[0-9a-f]{2})\s+yes",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any):
        v = self.cli("brctl showmacs br0", cached=True)
        macs = sorted(self.rx_mac.findall(v))
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
