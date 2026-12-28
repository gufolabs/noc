# ---------------------------------------------------------------------
# Cisco.FWSM.get_version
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

from .profile import CiscoFWSMProfile

rx_ver = re.compile(
    r"FWSM Firewall Version (?P<version>\S+).*Hardware:\s+(?P<platform>\S+),",
    re.MULTILINE | re.DOTALL,
)


class Script(BaseGetVersion[CiscoFWSMProfile]):
    name = "Cisco.FWSM.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        self.cli("terminal pager 0")
        v = self.cli("show version")
        match = ensure_search(rx_ver, v)
        return {
            "vendor": "Cisco",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
