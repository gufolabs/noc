# ---------------------------------------------------------------------
# ZTE.ZXA10.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ZTEZXA10Profile

# re modules


class Script(BaseGetVersion[ZTEZXA10Profile]):
    name = "ZTE.ZXA10.get_version"
    cache = True

    rx_version = re.compile(
        r"^System Description: (?P<platform>\S+) Version (?P<version>\S+) Software,", re.MULTILINE
    )
    rx_version2 = re.compile(
        r"^ZXA10 (?P<platform>\S+)\s*\n"
        r"^ZTE ZXA10 Software, Version: (?P<version>\S+), Release software",
        re.MULTILINE,
    )
    rx_version3 = re.compile(
        r"^ZXPON (?P<platform>\S+) Software, Version (?P<version>\S+)",
        re.MULTILINE,
    )
    rx_serial = re.compile(r"^\d+\s+\S+_Shelf\s+\S+\s+(?P<serial>\d+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        try:
            v = self.cli("show system-group", cached=True)
            match = self.rx_version.search(v)
            if match is None:
                match = self.ensure_search(self.rx_version3, v)
        except self.CLISyntaxError:
            v = self.cli("show software", cached=True)
            match = self.ensure_search(self.rx_version2, v)
        r = {
            "vendor": "ZTE",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
        with suppress(self.CLISyntaxError):
            v = self.cli("show backboard ")
            match = self.rx_serial.search(v)
            if match:
                r["attributes"] = {}
                r["attributes"]["Serial Number"] = match.group("serial")
        return cast("GetVersion", r)
