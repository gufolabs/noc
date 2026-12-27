# ---------------------------------------------------------------------
# Orion.NOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import OrionNOSProfile


class Script(BaseGetVersion[OrionNOSProfile]):
    name = "Orion.NOS.get_version"
    cache = True

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.profile.get_version(self)
        return {
            "vendor": "Orion",
            "platform": v["platform"].strip(),
            "version": v["version"],
            "attributes": {
                "Serial Number": v["serial"],
                "Boot PROM": v["bootprom"],
                "HW version": v["hardware"],
            },
        }
