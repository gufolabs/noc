# ---------------------------------------------------------------------
# Ubiquiti.Controller.get_uptime
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_uptime import BaseGetUptime

from .profile import UbiquitiControllerProfile


class Script(BaseGetUptime[UbiquitiControllerProfile]):
    name = "Ubiquiti.Controller.get_uptime"
    cache = True

    def execute(self) -> float | None:
        v = self.http.get("/v2/api/info", json=True)
        # uptime
        return float(v["system"]["uptime"])
