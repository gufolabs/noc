# ---------------------------------------------------------------------
# GWD.GFA.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import GWDGFAProfile


class Script(BaseGetVersion[GWDGFAProfile]):
    name = "GWD.GFA.get_version"
    cache = True

    rx_version = re.compile(r"^ProductOS Version (?P<version>\S+)", re.MULTILINE)
    rx_hardware = re.compile(
        r"^CHASSIS : (?P<platform>\S+)\s+(?P<hardware>\S+)\s+\d{4}\-\d\d\-\d\d\s+(?P<serial>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_version, v)
        version = match.group("version")
        match = self.ensure_search(self.rx_hardware, v)

        return {
            "vendor": "GWD",
            "platform": match.group("platform"),
            "version": version,
            "attributes": {
                "HW version": match.group("hardware"),
                "Serial Number": match.group("serial"),
            },
        }
