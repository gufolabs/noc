# ---------------------------------------------------------------------
# OneAccess.TDRE.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import OneAccessTDREProfile


class Script(BaseGetVersion[OneAccessTDREProfile]):
    name = "OneAccess.TDRE.get_version"
    cache = True

    rx_ver = re.compile(
        r'sysDescr = "(?P<platform>\S+).+?(?P<version>\S+)\s\S+\s\S+"$', re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        self.cli("SELGRP Status")
        match = self.ensure_search(self.rx_ver, self.cli("GET /"))
        return {
            "vendor": "OneAccess",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
