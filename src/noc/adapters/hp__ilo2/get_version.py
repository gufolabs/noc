# ---------------------------------------------------------------------
# HP.iLO2.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import HPiLO2Profile

rx_ver = re.compile(r"version=(?P<version>\S+)")


class Script(BaseGetVersion[HPiLO2Profile]):
    name = "HP.iLO2.get_version"
    cache = True

    def execute(self) -> GetVersion:
        v = self.cli("show /map1/firmware1/ version")
        match = rx_ver.search(v)
        return {"vendor": "HP", "platform": "iLO2", "version": match.group("version")}
