# ----------------------------------------------------------------------
# Eltex.MES5448.get_chassis_id
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import EltexMES5448Profile


class Script(BaseGetChassisID[EltexMES5448Profile]):
    name = "Eltex.MES5448.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^Burned In MAC Address\.+ (?P<mac>\S+)\s*\n", re.MULTILINE)

    def execute(self, **kwargs: Any):
        match = self.ensure_search(self.rx_mac, self.cli("show version", cached=True))
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
