# ---------------------------------------------------------------------
# IRE-Polus.Horizon.get_uptime
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetuptime import BaseGetUptime

from .profile import IREPolusHorizonProfile, PolusParam


class Script(BaseGetUptime[IREPolusHorizonProfile]):
    """
    Returns system uptime in seconds
    """

    name = "IRE-Polus.Horizon.get_uptime"
    requires = []

    def execute(self) -> float | None:
        crate, cu_slot = self.profile.get_cu_slot(self)
        v = self.http.get(
            f"/api/devices/params?crateId={crate}&slotNumber={cu_slot}&names=Time&fields=name,value,description",
            json=True,
        )
        for p in v["params"]:
            p = PolusParam.from_code(**p)
            if p.name == "Time":
                return float(p.value)
        return None
