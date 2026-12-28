# ----------------------------------------------------------------------
# AddPac.APOS.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.text import ensure_search

from .profile import AddPacAPOSProfile

rx_ver = re.compile(
    r"(?P<platform>\S+) System software Revision (?P<version>\S+)",
    re.MULTILINE | re.DOTALL | re.IGNORECASE,
)


class Script(BaseGetVersion[AddPacAPOSProfile]):
    name = "AddPac.APOS.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version")
        match = ensure_search(rx_ver, v)
        return {
            "vendor": "AddPac",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
