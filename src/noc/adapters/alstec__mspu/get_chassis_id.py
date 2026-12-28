# ---------------------------------------------------------------------
# Alstec.MSPU.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import AlstecMSPUProfile


class Script(BaseGetChassisID[AlstecMSPUProfile]):
    name = "Alstec.MSPU.get_chassis_id"
    cache = True

    def execute(self, **kwargs: Any):
        r = []
        v = self.scripts.get_mac_address_table()
        r.extend(
            {"first_chassis_mac": i["mac"], "last_chassis_mac": i["mac"]}
            for i in v
            if i["type"] == "C"
        )
        return r
