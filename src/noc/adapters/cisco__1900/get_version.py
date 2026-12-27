# ---------------------------------------------------------------------
# Cisco.IOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import Cisco1900Profile


class Script(BaseGetVersion[Cisco1900Profile]):
    name = "Cisco.1900.get_version"
    cache = True

    rx_ver = re.compile(
        r"Version (?P<version>\S+).+cisco (?P<platform>Catalyst \d+? \S+? processor)",
        re.MULTILINE | re.DOTALL,
    )
    rx_ver1 = re.compile(
        r"^Cisco IOS Software,\s+(?P<platform>.+?) Software "
        r"\((?P<image>[^)]+)\), Version (?P<version>[^\s,]+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.rx_ver.match(v)
        if match:
            return {
                "vendor": "Cisco",
                "platform": match.group("platform"),
                "version": match.group("version"),
            }
        match = self.rx_ver1.match(v)
        if match:
            return {
                "vendor": "Cisco",
                "platform": match.group("platform"),
                "version": match.group("version"),
                "attributes": {"image": match.group("image")},
            }
        raise self.NotSupportedError
