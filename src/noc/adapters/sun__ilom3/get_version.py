# ---------------------------------------------------------------------
# Sun.iLOM3.get_version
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

from .profile import SuniLOM3Profile

rx_ver = re.compile(r"SP firmware (?P<version>\S+)")


class Script(BaseGetVersion[SuniLOM3Profile]):
    name = "Sun.iLOM3.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("version")
        match = ensure_search(rx_ver, v)
        return {"vendor": "Sun", "platform": "iLOM3", "version": match.group("version")}
