# ---------------------------------------------------------------------
# Brocade.IronWare.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import BrocadeIronWareProfile


class Script(BaseGetChassisID[BrocadeIronWareProfile]):
    name = "Brocade.IronWare.get_chassis_id"
    rx_mac = re.compile(
        r"([0-9a-f]{4}.[0-9a-f]{4}.[0-9a-f]{4})", re.IGNORECASE | re.MULTILINE | re.DOTALL
    )

    def execute_cli(self, **kwargs: Any):
        v = self.cli("show chassis", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        mac = match.group(1)
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
