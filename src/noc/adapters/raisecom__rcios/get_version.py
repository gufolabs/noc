# ----------------------------------------------------------------------
# Raisecom.RCIOS.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.text import parse_kv

from .profile import RaisecomRCIOSProfile


class Script(BaseGetVersion[RaisecomRCIOSProfile]):
    name = "Raisecom.RCIOS.get_version"
    cache = True

    kv_map = {
        "version": "version",
        "device": "platform",
        "serial number": "serial",
        "bootrom version": "bootprom",
        "ios version": "hw_version",
    }

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        r = parse_kv(self.kv_map, v, sep=":")
        return {
            "vendor": "Raisecom",
            "platform": r["platform"],
            "version": r["version"],
            "attributes": {
                "Serial Number": r["serial"],
                "Boot PROM": r["bootprom"],
                "HW version": r["hw_version"],
            },
        }
