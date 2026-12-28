# ---------------------------------------------------------------------
# Cisco.CatOS.get_version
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

from .profile import CiscoCatOSProfile

rx_platform = re.compile(
    r"^Hardware\s+Version:\s+[0-9.]+\s+Model:\s+(?P<platform>\S+)\s+Serial\s+#:\s+\S+$",
    re.MULTILINE | re.DOTALL,
)
rx_version = re.compile(
    r"^\S+\s+Software,\s+Version\s+\S+:\s+(?P<version>\S+)", re.MULTILINE | re.DOTALL
)


class Script(BaseGetVersion[CiscoCatOSProfile]):
    name = "Cisco.CatOS.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version")
        platform = ensure_search(rx_platform, v).group("platform")
        version = ensure_search(rx_version, v).group("version")
        return {"vendor": "Cisco", "platform": platform, "version": version}
