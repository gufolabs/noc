# ---------------------------------------------------------------------
# Zyxel.ZyNOSv2.get_version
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

from .profile import ZyxelZyNOSv2Profile

rx_ver = re.compile(r"^(?P<platform>.+?) version (?P<version>.+?)\s+", re.MULTILINE | re.DOTALL)


class Script(BaseGetVersion[ZyxelZyNOSv2Profile]):
    name = "Zyxel.ZyNOSv2.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("version")
        match = ensure_search(rx_ver, v)
        return {
            "vendor": "Zyxel",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
