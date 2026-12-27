# ----------------------------------------------------------------------
# Alcatel.7324RU.get_chassis_id
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import Alcatel7324RUProfile


class Script(BaseGetChassisID[Alcatel7324RUProfile]):
    name = "Alcatel.7324RU.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"MAC address: (?P<mac>\S+)")

    def execute(self, **kwargs: Any):
        v = self.cli("sys info show", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
