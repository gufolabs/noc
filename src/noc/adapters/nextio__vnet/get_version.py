# ---------------------------------------------------------------------
# NextIO.vNet.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import NextIOvNetProfile


class Script(BaseGetVersion[NextIOvNetProfile]):
    name = "NextIO.vNet.get_version"
    cache = True

    rx_ver = re.compile(
        r"Assembly Model Name\s+(?P<platform>.+?)$.*Firmware Version\s+(?P<version>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show versions")
        match = self.ensure_search(self.rx_ver, v)
        return {
            "vendor": "NextIO",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
