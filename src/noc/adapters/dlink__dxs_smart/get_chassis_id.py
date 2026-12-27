# ---------------------------------------------------------------------
# DLink.DxS_Smart.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import DLinkDxSSmartProfile


class Script(BaseGetChassisID[DLinkDxSSmartProfile]):
    name = "DLink.DxS_Smart.get_chassis_id"
    cache = True

    rx_ver = re.compile(r"^MAC Address\s+:\s*(?P<id>\S+)", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        match = self.ensure_search(self.rx_ver, self.cli("show switch", cached=True))
        mac = match.group("id")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
