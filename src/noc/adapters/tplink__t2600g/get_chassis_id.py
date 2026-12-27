# ---------------------------------------------------------------------
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import TPLinkT2600GProfile


class Script(BaseGetChassisID[TPLinkT2600GProfile]):
    name = "TPLink.T2600G.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"Mac Address\s+- (?P<mac>.+)$", re.MULTILINE)

    def execute_cli(self, **kwargs: Any):
        v = self.cli("show system-info", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
