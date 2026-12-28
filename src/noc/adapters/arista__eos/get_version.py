# ---------------------------------------------------------------------
# Arista.EOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import AristaEOSProfile


class Script(BaseGetVersion[AristaEOSProfile]):
    name = "Arista.EOS.get_version"
    cache = True

    rx_ver = re.compile(
        r"Arista\s+(?P<platform>\S+).+Software image version:\s+(?P<version>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        return {
            "vendor": "Arista",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
