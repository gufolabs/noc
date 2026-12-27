# ---------------------------------------------------------------------
# Harmonic.DiviComElectra.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import HarmonicDiviComElectraProfile


class Script(BaseGetVersion[HarmonicDiviComElectraProfile]):
    name = "Harmonic.DiviComElectra.get_version"

    rx_version = re.compile(r" CodeVersion=\"(?P<ver>.*?)\"", re.DOTALL | re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        version = ""
        with suppress(Exception):
            data = self.scripts.get_config()
            match = self.rx_version.search(data)
            if match:
                version = match.group("ver")

        return {
            "vendor": "Harmonic",
            "platform": "DiviComElectra",
            "version": version or "Unknown",
        }
