# ---------------------------------------------------------------------
# Nortel.BayStack425.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import NortelBayStack425Profile


class Script(BaseGetVersion[NortelBayStack425Profile]):
    name = "Nortel.BayStack425.get_version"
    cache = True

    rx_platform = re.compile(r"^sysDescr:\s+(?P<platform>.+?)  ", re.MULTILINE | re.DOTALL)
    rx_version = re.compile(r" SW:(?P<version>\S+)$", re.MULTILINE | re.DOTALL)

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show sys-info")
        platform = self.ensure_search(self.rx_platform, v).group("platform")
        version = self.ensure_search(self.rx_version, v).group("version")
        return {"vendor": "Nortel", "platform": platform, "version": version}
