# ---------------------------------------------------------------------
# Sun.iLOM3.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import SuniLOM3Profile

rx_ver = re.compile(r"SP firmware (?P<version>\S+)")


class Script(BaseGetVersion[SuniLOM3Profile]):
    name = "Sun.iLOM3.get_version"
    cache = True

    def execute(self) -> GetVersion:
        v = self.cli("version")
        match = rx_ver.search(v)
        return {"vendor": "Sun", "platform": "iLOM3", "version": match.group("version")}
