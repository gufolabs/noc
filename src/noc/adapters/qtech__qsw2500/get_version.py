# ---------------------------------------------------------------------
# Qtech.QSW2500.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import QtechQSW2500Profile


class Script(BaseGetVersion[QtechQSW2500Profile]):
    name = "Qtech.QSW2500.get_version"
    cache = True

    def execute_cli(self) -> GetVersion:
        ver = self.cli("show version", cached=True)
        match = self.profile.rx_ver.search(ver)
        return {
            "vendor": "Qtech",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {
                "Boot PROM": match.group("bootprom"),
                "HW version": match.group("hardware"),
                "Serial Number": match.group("serial"),
            },
        }
