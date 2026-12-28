# ---------------------------------------------------------------------
# f5.BIGIP.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import f5BIGIPProfile

rx_ver = re.compile("BIG-IP Version (?P<version>.+?)$", re.MULTILINE)


class Script(BaseGetVersion[f5BIGIPProfile]):
    name = "f5.BIGIP.get_version"
    cache = True

    rx_version = re.compile(
        r"Product\s+(?P<platform>\S+).+Version\s+(?P<version>\S+)", re.MULTILINE | re.DOTALL
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show /sys version")
        match = self.ensure_search(self.rx_version, v)
        return {
            "vendor": "f5",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
