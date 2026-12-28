# ---------------------------------------------------------------------
# Dell.Powerconnect55xx.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import DellPowerconnect55xxProfile


class Script(BaseGetVersion[DellPowerconnect55xxProfile]):
    name = "Dell.Powerconnect55xx.get_version"
    cache = True
    rx_55xx_hw = re.compile(r"^Type:\s+PowerConnect (?P<platform>\S+)", re.MULTILINE)
    rx_55xx_fw = re.compile(
        r"^\d\s+\d\s+\S+\s+(?P<version>\S+)\s+\S+\s+\S+\s+Active\*", re.MULTILINE
    )
    rx_55xx_ser = re.compile(r"^\s+\d\s+(?P<serial>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        s = self.cli("show system unit 1", cached=True)
        match = self.ensure_search(self.rx_55xx_hw, s)
        platform = match.group("platform")
        s = self.cli("show bootvar", cached=True)
        match = self.ensure_search(self.rx_55xx_fw, s)
        version = match.group("version")
        s = self.cli("show system id", cached=True)
        match = self.ensure_search(self.rx_55xx_ser, s)
        serial = match.group("serial")
        return {
            "vendor": "Dell",
            "platform": platform,
            "version": version,
            "attributes": {"Serial Number": serial},
        }
