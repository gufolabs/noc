# ---------------------------------------------------------------------
# Juniper.SRCPE.get_version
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

from .profile import JuniperSRCPEProfile

rx_ver = re.compile(
    r"Product Name\s+(?P<platform>\S+).+Software version\[(?P<version>[^\]]+)\]",
    re.MULTILINE | re.DOTALL,
)


class Script(BaseGetVersion[JuniperSRCPEProfile]):
    name = "Juniper.SRCPE.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version information")
        match = ensure_search(rx_ver, v)
        return {
            "vendor": "Juniper",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
