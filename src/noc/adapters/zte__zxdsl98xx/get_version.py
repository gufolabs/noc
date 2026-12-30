# ---------------------------------------------------------------------
# ZTE.ZXDSL98xx.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ZTEZXDSL98xxProfile

# re modules


class Script(BaseGetVersion[ZTEZXDSL98xxProfile]):
    name = "ZTE.ZXDSL98xx.get_version"
    cache = True

    rx_ver = re.compile(
        r"^(?P<platform>ZXDSL98\S+).+\n"
        r"^\s*\n"
        r"^The active version file name is: .+\n"
        r"^Main version name\s+: (?P<version>\S+)",
        re.MULTILINE,
    )
    rx_ver2 = re.compile(
        r"^SCC[FV]\s+MVER\s+V(?P<version>\S+)\s+\d+\s+VALID\s+\d+\s+active\s+(?P<platform>\S+)[Vv]\S+",
        re.MULTILINE,
    )
    rx_system = re.compile(
        r"^Backplane sn\s+:\s+(?P<serial>\S+)",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        r = {}
        v = self.cli("show version", cached=True)
        match = self.rx_ver.search(v)
        if match:
            r = {
                "vendor": "ZTE",
                "platform": match.group("platform"),
                "version": match.group("version"),
            }
        match = self.rx_ver2.search(v)
        if match:
            r = {
                "vendor": "ZTE",
                "platform": f"ZXDSL {match.group('platform').upper()}",
                "version": match.group("version"),
            }
        v = self.cli("show system", cached=True)
        match = self.rx_system.search(v)
        if match:
            r["attributes"] = {}
            r["attributes"]["Serial Number"] = match.group("serial")
        return cast("GetVersion", r)
        raise self.NotSupportedError
