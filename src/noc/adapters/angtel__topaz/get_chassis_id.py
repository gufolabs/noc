# ---------------------------------------------------------------------
# Angtel.Topaz.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import AngtelTopazProfile


class Script(BaseGetChassisID[AngtelTopazProfile]):
    name = "Angtel.Topaz.get_chassis_id"
    cache = True

    always_prefer = "S"

    rx_mac = re.compile(r"^System MAC Address:\s+(?P<mac>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any):
        match = self.ensure_search(self.rx_mac, self.cli("show system", cached=True))
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
