# ---------------------------------------------------------------------
# Ericsson.MINI_LINK.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EricssonMINILINKProfile


class Script(BaseGetVersion[EricssonMINILINKProfile]):
    name = "Ericsson.MINI_LINK.get_version"
    cache = True

    rx_ver = re.compile(
        r"^Active SBL\s+: CXP: \S+ MINI-LINK (?P<platform>\S+) (?P<version>\S+)", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        ver = self.cli_clean("show version", cached=True)
        match = self.ensure_search(self.rx_ver, ver)
        return {
            "vendor": "Ericsson",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
