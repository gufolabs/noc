# ---------------------------------------------------------------------
# Mellanox.Onyx.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import MellanoxOnyxProfile


class Script(BaseGetChassisID[MellanoxOnyxProfile]):
    name = "Mellanox.Onyx.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^\s+Chassis id: (\S+)\s*\n", re.MULTILINE)

    def execute_cli(self, **kwargs: Any):
        c = self.cli("show lldp local", cached=True)
        mac = self.ensure_search(self.rx_mac, c).group(1)
        return [{"first_chassis_mac": mac, "last_chassis_mac": mac}]
