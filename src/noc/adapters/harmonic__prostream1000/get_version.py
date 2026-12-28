# ---------------------------------------------------------------------
# Harmonic.ProStream1000.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import HarmonicProStream1000Profile


class Script(BaseGetVersion[HarmonicProStream1000Profile]):
    name = "Harmonic.ProStream1000.get_version"

    rx_version = re.compile(r" SwVersion=\"(?P<ver>.*?)\"", re.DOTALL | re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        version = ""
        data = self.scripts.get_config()
        match = self.rx_version.search(data)
        if match:
            version = match.group("ver")

        return {
            "vendor": "Harmonic",
            "platform": "ProStream 1000",
            "version": version or "Unknown",
        }
