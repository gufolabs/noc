# ---------------------------------------------------------------------
# Eltex.MA4000.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EltexMA4000Profile


class Script(BaseGetVersion[EltexMA4000Profile]):
    name = "Eltex.MA4000.get_version"
    cache = True

    rx_version = re.compile(r"^\s+Firmware version: (?P<version>\d+\S+)", re.MULTILINE)
    rx_serial = re.compile(r"^\s+Serial number: (?P<serial>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        ver = self.cli("show system information 1", cached=True)
        if "Unit 1 is unavaible" in ver or "Failed to get factory information for unit 1" in ver:
            ver = self.cli("show system information 2", cached=True)
        match = self.ensure_search(self.rx_version, ver)
        version = match.group("version")
        match = self.ensure_search(self.rx_serial, ver)
        serial = match.group("serial")

        return {
            "vendor": "Eltex",
            "platform": "MA4000",
            "version": version,
            "attributes": {"Serial Number": serial},
        }
