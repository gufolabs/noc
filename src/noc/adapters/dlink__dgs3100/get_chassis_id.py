# ---------------------------------------------------------------------
# DLink.DGS3100.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import DLinkDGS3100Profile


class Script(BaseGetChassisID[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_chassis_id"
    cache = True
    rx_mac = re.compile(r"^MAC Address\s+\:\s+(?P<mac>\S+)\s*$", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        v = self.cli("show switch", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        mac = match.group("mac")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
