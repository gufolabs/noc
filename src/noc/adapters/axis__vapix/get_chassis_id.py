# ---------------------------------------------------------------------
# Axis.VAPIX.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import AxisVAPIXProfile


class Script(BaseGetChassisID[AxisVAPIXProfile]):
    name = "Axis.VAPIX.get_chassis_id"
    cache = True

    def execute(self, **kwargs: Any):
        macs = []
        c = self.profile.get_dict(self)
        for i in range(4):  # for future models
            mac = c.get(f"root.Network.eth{int(i)}.MACAddress")
            if mac is not None:
                macs.append(mac)
        return [{"first_chassis_mac": m, "last_chassis_mac": m} for m in sorted(macs)]
