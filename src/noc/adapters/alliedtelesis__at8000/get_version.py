# ---------------------------------------------------------------------
# AlliedTelesis.AT8000.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import AlliedTelesisAT8000Profile


class Script(BaseGetVersion[AlliedTelesisAT8000Profile]):
    name = "AlliedTelesis.AT8000.get_version"
    cache = True

    rx_ver = re.compile(
        r"^\s*Application Software Version\s*\.+ AT-S39 v(?P<version>\S+)\s*\n", re.MULTILINE
    )
    rx_platform = re.compile(
        r"^\s*Serial Number\s*\.+ (?P<serial>\S+)\s*\n"
        r"^\s*Model Name\s*\.+ (?P<platform>AT\S+)\s*\n",
        re.MULTILINE,
    )
    rx_bootprom = re.compile(
        r"^\s*Bootloader Version\s*\.+ \S+ v(?P<bootprom>\S+)\s*\n", re.MULTILINE
    )

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show system")
        match = self.ensure_search(self.rx_platform, v)
        return {
            "vendor": "Allied Telesis",
            "platform": match.group("platform"),
            "version": self.ensure_search(self.rx_ver, v).group("version"),
            "attributes": {
                "Boot PROM": self.ensure_search(self.rx_bootprom, v).group("bootprom"),
                "Serial Number": match.group("serial"),
            },
        }
