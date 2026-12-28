# ---------------------------------------------------------------------
# Zhone.MXK.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ZhoneMXKProfile


class Script(BaseGetVersion[ZhoneMXKProfile]):
    name = "Zhone.MXK.get_version"
    cache = True

    rx_ver = re.compile(r"software version MXK (?P<version>\S+)")
    rx_platform = re.compile(r"^(?P<platform>MXK \d+)\s*\n", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("swversion", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        version = match.group("version")
        v = self.cli("slots", cached=True)
        match = self.ensure_search(self.rx_platform, v)
        platform = match.group("platform")
        return {"vendor": "Zhone", "version": version, "platform": platform}
