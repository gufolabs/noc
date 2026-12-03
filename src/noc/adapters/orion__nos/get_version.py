# ---------------------------------------------------------------------
# Orion.NOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import OrionNOSProfile


class Script(BaseGetVersion[OrionNOSProfile]):
    name = "Orion.NOS.get_version"
    cache = True

    def execute_cli(self) -> GetVersion:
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
