# ---------------------------------------------------------------------
# Alstec.MSPU.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import AlstecMSPUProfile


class Script(BaseGetVersion[AlstecMSPUProfile]):
    name = "Alstec.MSPU.get_version"
    cache = True

    rx_ver1 = re.compile(
        r"Chip\s\d:\sHW\sVer\s*(?P<hw_ver>\S+)\s*FW\sVer\s(?P<sw_ver>\S+)", re.IGNORECASE
    )
    rx_ver2 = re.compile(r"^software v\.(?P<version>\S+) ", re.MULTILINE)
    rx_ver3 = re.compile(r"Build:\s+MKC-IP\s+(?P<platform>\S+)\s+(?P<version>\S+\s+\(\S+\))")

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        platform = "MSPU"
        try:
            c = self.cli("context dslam version ", cached=True)
            match = self.ensure_search(self.rx_ver1, c)
            return {
                "vendor": "Alstec",
                "platform": platform,
                "version": match.group("sw_ver"),
                "attributes": {"HW version": match.group("hw_ver")},
            }
        except self.CLISyntaxError:
            c = self.cli("version", cached=True)
            match = self.rx_ver2.search(c)
            if not match:
                match = self.ensure_search(self.rx_ver3, c)
                platform = match.group("platform")
            return {"vendor": "Alstec", "platform": platform, "version": match.group("version")}
