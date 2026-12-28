# ---------------------------------------------------------------------
# Mellanox.Cumulus.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mac import MAC
from noc.core.text import parse_table

from .profile import MellanoxCumulusProfile


class Script(BaseGetChassisID[MellanoxCumulusProfile]):
    name = "Mellanox.Cumulus.get_chassis_id"
    cache = True

    def execute_cli(self, **kwargs: Any):
        v = self.cli("decode-syseeprom", cached=True)
        for i in parse_table(v, max_width=250):
            if i[0] == "Base MAC Address":
                base = i[3]
            elif i[0] == "MAC Addresses":
                count = int(i[3])
        return [{"first_chassis_mac": base, "last_chassis_mac": MAC(base).shift(count - 1)}]
