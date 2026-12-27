# ---------------------------------------------------------------------
# OS.FreeBSD.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import OSFreeBSDProfile


class Script(BaseGetVersion[OSFreeBSDProfile]):
    name = "OS.FreeBSD.get_version"
    cache = True
    rx_ver = re.compile(r"(?P<version>\S+)\s+(?P<platform>\S+)")

    def execute(self, **kwargs: Any) -> GetVersion:
        match = self.ensure_search(self.rx_ver, self.cli("uname -m -r"))
        return {
            "vendor": "FreeBSD",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
