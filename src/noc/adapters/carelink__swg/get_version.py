# ----------------------------------------------------------------------
# Carelink.SWG.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import CarelinkSWGProfile


class Script(BaseGetVersion[CarelinkSWGProfile]):
    name = "Carelink.SWG.get_version"
    cache = True

    rx_ver = re.compile(r"Software Version: (?P<platform>\S+) Ver:(?P<version>\S+)")

    def execute(self) -> GetVersion:
        match = self.rx_ver.search(self.cli("show system", cached=True))
        return {
            "vendor": "Carelink",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
