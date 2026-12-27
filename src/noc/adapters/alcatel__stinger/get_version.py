# ----------------------------------------------------------------------
# Alcatel.Stinger.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import AlcatelStingerProfile


class Script(BaseGetVersion[AlcatelStingerProfile]):
    name = "Alcatel.Stinger.get_version"
    cache = True

    rx_ver = re.compile(
        r"Software version (?P<version>\S+)\n\n"
        r"Hardware revision:\s(?P<revision>\S+)\s*(?P<platform>\S+).+",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("version")
        match = self.rx_ver.search(v)
        if not match:
            raise self.UnexpectedResultError
        return {
            "vendor": "Alcatel",
            "version": match.group("version"),
            "platform": match.group("platform"),
            "revision": match.group("revision"),
        }
