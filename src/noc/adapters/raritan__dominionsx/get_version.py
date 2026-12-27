# ---------------------------------------------------------------------
# Raritan.DominionSX.get_version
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

from .profile import RaritanDominionSXProfile

rx_ver = re.compile(r"Firmware Version : (?P<version>\S+)", re.MULTILINE)


class Script(BaseGetVersion[RaritanDominionSXProfile]):
    name = "Raritan.DominionSX.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version")
        match = ensure_search(rx_ver, v)
        return {"vendor": "Raritan", "platform": "SX", "version": match.group("version")}
