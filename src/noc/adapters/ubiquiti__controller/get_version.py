# ---------------------------------------------------------------------
# Ubiquiti.Controller.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import UbiquitiControllerProfile


class Script(BaseGetVersion[UbiquitiControllerProfile]):
    name = "Ubiquiti.Controller.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.http.get("/v2/api/info", json=True)
        # uptime
        return {
            "vendor": "Ubiquiti",
            "platform": v["system"]["standalone"]["platform_type"],
            "version": v["system"]["version"],
        }
