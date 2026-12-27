# ---------------------------------------------------------------------
# Eltex.MA4000.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import EltexMA4000Profile


class Script(BaseGetChassisID[EltexMA4000Profile]):
    name = "Eltex.MA4000.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^\s+MAC address:\s+(?P<mac>\S+)\s*$", re.MULTILINE)

    def execute(self, **kwargs: Any):
        r = []
        for i in ["1", "2"]:
            c = self.cli(f"show system information {i}", cached=True)
            match = self.rx_mac.search(c)
            if match:
                r.append(
                    {
                        "first_chassis_mac": match.group("mac"),
                        "last_chassis_mac": match.group("mac"),
                    }
                )
        return r
