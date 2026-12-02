# ---------------------------------------------------------------------
# Juniper.SRCPE.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import JuniperSRCPEProfile

rx_ver = re.compile(
    r"Product Name\s+(?P<platform>\S+).+Software version\[(?P<version>[^\]]+)\]",
    re.MULTILINE | re.DOTALL,
)


class Script(BaseGetVersion[JuniperSRCPEProfile]):
    name = "Juniper.SRCPE.get_version"
    cache = True

    def execute(self) -> GetVersion:
        v = self.cli("show version information")
        match = rx_ver.search(v)
        return {
            "vendor": "Juniper",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
