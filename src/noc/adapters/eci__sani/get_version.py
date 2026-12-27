# ----------------------------------------------------------------------
# ECI.SANI.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ECISANIProfile


class Script(BaseGetVersion[ECISANIProfile]):
    name = "ECI.SANI.get_version"
    cache = True

    rx_ver = re.compile(
        r"^\s*NI CARD TYPE\s+: (?P<platform>.+)\n^\s*NI SW VERSION NAME\s+: (?P<version>.+)\n",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        match = self.ensure_search(self.rx_ver, self.cli("ver"))
        return {
            "vendor": "ECI",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
