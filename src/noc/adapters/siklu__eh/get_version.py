# ---------------------------------------------------------------------
# Siklu.EH.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import SikluEHProfile


class Script(BaseGetVersion[SikluEHProfile]):
    name = "Siklu.EH.get_version"
    cache = True

    rx_sys = re.compile(r"^system description\s+: (?P<platform>.+?)$", re.MULTILINE)
    rx_ver = re.compile(r"^\d+\s+(?P<version>\S+)\s+(\S+\s+\S+\s+)?yes\s+\S+\s+\S+", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show sw")
        match_ver = self.ensure_search(self.rx_ver, v)

        v = self.cli("show system description")
        match_sys = self.ensure_search(self.rx_sys, v)
        return {
            "vendor": "Siklu",
            "platform": match_sys.group("platform"),
            "version": match_ver.group("version"),
        }
