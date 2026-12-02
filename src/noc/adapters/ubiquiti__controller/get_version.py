# ---------------------------------------------------------------------
# Ubiquiti.Controller.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import UbiquitiControllerProfile


class Script(BaseGetVersion[UbiquitiControllerProfile]):
    name = "Ubiquiti.Controller.get_version"
    cache = True

    def execute(self) -> GetVersion:
        v = self.http.get("/v2/api/info", json=True)
        # uptime
        return {
            "vendor": "Ubiquiti",
            "platform": v["system"]["standalone"]["platform_type"],
            "version": v["system"]["version"],
        }
