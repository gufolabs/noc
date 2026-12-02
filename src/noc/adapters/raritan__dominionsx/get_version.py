# ---------------------------------------------------------------------
# Raritan.DominionSX.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import RaritanDominionSXProfile

rx_ver = re.compile(r"Firmware Version : (?P<version>\S+)", re.MULTILINE)


class Script(BaseGetVersion[RaritanDominionSXProfile]):
    name = "Raritan.DominionSX.get_version"
    cache = True

    def execute(self) -> GetVersion:
        v = self.cli("show version")
        match = rx_ver.search(v)
        return {"vendor": "Raritan", "platform": "SX", "version": match.group("version")}
