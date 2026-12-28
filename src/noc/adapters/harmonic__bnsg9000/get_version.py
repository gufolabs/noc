# ---------------------------------------------------------------------
# Harmonic.bNSG9000.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# __author__ = 'FeNikS'
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import HarmonicbNSG9000Profile

rx_version = re.compile(r" SwVersion=\"(?P<ver>.*?)\"", re.DOTALL | re.MULTILINE)


class Script(BaseGetVersion[HarmonicbNSG9000Profile]):
    name = "Harmonic.bNSG9000.get_version"

    def execute(self, **kwargs: Any) -> GetVersion:
        version = ""
        data = self.scripts.get_config()
        match = rx_version.search(data)
        if match:
            version = match.group("ver")

        return {
            "vendor": "Harmonic",
            "platform": "bNSG 9000",
            "version": version or "Unknown",
        }
