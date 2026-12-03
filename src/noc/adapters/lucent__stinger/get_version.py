# ---------------------------------------------------------------------
#  Lucent.Stinger.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import LucentStingerProfile


class Script(BaseGetVersion[LucentStingerProfile]):
    name = "Lucent.Stinger.get_version"
    cache = True

    rx_ver = re.compile(
        r"Software version\s*(?P<version>\S+)\n(\n|)"
        r"Hardware revision:\s(?P<revision>\S+)\s+(?P<platform>\S+)\s"
        r"(?P<description>.+)",
        re.IGNORECASE | re.MULTILINE,
    )

    def execute(self) -> GetVersion:
        r = {}
        v = self.cli("version")
        match = self.rx_ver.match(v)

        if match:
            r = {
                "vendor": "Lucent",
                "platform": match.group("platform"),
                "version": match.group("version"),
                "attributes": {"HW version": match.group("revision")},
            }

        return r
