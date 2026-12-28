# ---------------------------------------------------------------------
# Dell.Powerconnect62xx.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import DellPowerconnect62xxProfile


class Script(BaseGetVersion[DellPowerconnect62xxProfile]):
    name = "Dell.Powerconnect62xx.get_version"
    cache = True
    rx_ver = re.compile(
        r"Machine Model\.+ (?P<platform>\S+).+?"
        r"Serial Number\.+ (?P<serial>\S+).+?"
        r"Software Version\.+ (?P<version>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        s = self.cli("show tech-support", cached=True)
        match = self.ensure_search(self.rx_ver, s)
        return {
            "vendor": "Dell",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {"Serial Number": match.group("serial")},
        }
