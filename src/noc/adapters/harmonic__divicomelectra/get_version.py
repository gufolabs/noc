# ---------------------------------------------------------------------
# Harmonic.DiviComElectra.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress

# NOC modules
from noc.core.script.base import BaseScript
from noc.sa.interfaces.igetversion import IGetVersion


class Script(BaseScript):
    name = "Harmonic.DiviComElectra.get_version"
    interface = IGetVersion

    rx_version = re.compile(r" CodeVersion=\"(?P<ver>.*?)\"", re.DOTALL | re.MULTILINE)

    def execute(self):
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
