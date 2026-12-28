# ---------------------------------------------------------------------
# HP.iLO2.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.text import ensure_search

from .profile import HPiLO2Profile

rx_ver = re.compile(r"version=(?P<version>\S+)")


class Script(BaseGetVersion[HPiLO2Profile]):
    name = "HP.iLO2.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show /map1/firmware1/ version")
        match = ensure_search(rx_ver, v)
        return {"vendor": "HP", "platform": "iLO2", "version": match.group("version")}
