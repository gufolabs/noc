# ---------------------------------------------------------------------
# Cisco.DCMD9902.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import CiscoDCMProfile

rx_version = re.compile(r"BUILD=(?P<ver>.*?)$", re.DOTALL | re.MULTILINE)


class Script(BaseGetVersion[CiscoDCMProfile]):
    name = "Cisco.DCM.get_version"

    def execute(self, **kwargs: Any) -> GetVersion:
        version = ""
        data = self.cli("cat /app/bin/versions")
        match = rx_version.search(data)
        if match:
            version = match.group("ver")

        return {
            "vendor": "Cisco",
            "platform": "DCM D9902",
            "version": version or "Unknown",
        }
