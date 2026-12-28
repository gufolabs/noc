# ---------------------------------------------------------------------
# Zyxel.ZyNOS_EE.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ZyxelZyNOSEEProfile


class Script(BaseGetVersion[ZyxelZyNOSEEProfile]):
    name = "Zyxel.ZyNOS_EE.get_version"
    cache = True
    rx_ver = re.compile(
        r"^\sZyNOS version\s:\s+V?(?P<version>\S+).+^\sbootbase version\s:\s+V?(?P<bootprom>\S+).+^\sProduct Model\s:\s+(?P<platform>\S+).",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        ver = self.cli("sys mrd atsh")
        match = self.ensure_search(self.rx_ver, ver)
        return {
            "vendor": "Zyxel",
            "platform": match.group("platform") + "EE",
            "version": match.group("version"),
            "attributes": {"Boot PROM": match.group("bootprom")},
        }
