# ---------------------------------------------------------------------
# Force10.SFTOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import Force10SFTOSProfile


class Script(BaseGetVersion[Force10SFTOSProfile]):
    name = "Force10.SFTOS.get_version"

    rx_ver = re.compile(
        r"^Catalog Number\.+\s+(?P<platform>\S+).+?^Software Version\.+\s+(?P<version>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version")
        match = self.ensure_search(self.rx_ver, v)
        return {
            "vendor": "Force10",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
