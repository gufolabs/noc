# ---------------------------------------------------------------------
# NSN.hiX56xx.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import NSNhiX56xxProfile


class Script(BaseGetVersion[NSNhiX56xxProfile]):
    name = "NSN.hiX56xx.get_version"
    cache = True

    rx_ver = re.compile(r"System version\s+:\s+(?P<platform>\S+)/(?P<version>\S+)")

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show system-version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        return {
            "vendor": "NSN",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
