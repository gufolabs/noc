# ----------------------------------------------------------------------
# 3Com.SuperStack3_4400.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import _3ComSuperStack34400Profile


class Script(BaseGetVersion[_3ComSuperStack34400Profile]):
    name = "3Com.SuperStack3_4400.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.profile.get_hardware(self)
        return {
            "vendor": "3Com",
            "platform": v["platform"],
            "version": v["version"],
            "attributes": {
                "Boot PROM": v["bootprom"],
                "HW version": v["hardware"],
                "Serial Number": v["serial"],
            },
        }
