# ---------------------------------------------------------------------
# HP.GbE2.get_version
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

from .profile import HPGbE2Profile

rx_ver = re.compile(
    r"(?P<platform>\S+) L2/L3 Ethernet Blade Switch.+Software Version (?P<version>\S+)",
    re.MULTILINE | re.DOTALL,
)


class Script(BaseGetVersion[HPGbE2Profile]):
    name = "HP.GbE2.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("/info/sys/general")
        self.cli("/")
        match = ensure_search(rx_ver, v)
        return {
            "vendor": "HP",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
