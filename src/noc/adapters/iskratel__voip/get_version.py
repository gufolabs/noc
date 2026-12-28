# ---------------------------------------------------------------------
# Iskratel.VOIP.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import IskratelVOIPProfile


class Script(BaseGetVersion[IskratelVOIPProfile]):
    name = "Iskratel.VOIP.get_version"
    cache = True

    rx_ver = re.compile(r"^\s*MAIN: (?P<version>\S+)\s*\n", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        match = self.ensure_search(self.rx_ver, self.cli("show version"))
        return {"vendor": "Iskratel", "platform": "VOIP", "version": match.group("version")}
