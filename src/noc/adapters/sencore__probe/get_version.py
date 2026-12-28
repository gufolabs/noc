# ---------------------------------------------------------------------
# Sencore.Probe.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import SencoreProbeProfile


class Script(BaseGetVersion[SencoreProbeProfile]):
    name = "Sencore.Probe.get_version"

    rx_version = re.compile(
        r"<software_version>(?P<data>.*?)</software_version>", re.MULTILINE | re.DOTALL
    )
    rx_platform = re.compile(r"<product>(?P<data>.*?)</product>", re.MULTILINE | re.DOTALL)

    def execute(self, **kwargs: Any) -> GetVersion:
        platform = "Probe"
        version = "---"

        data = self.http.get("/probe/status")
        if data:
            match = self.rx_version.search(data)
            if match:
                version = match.group("data")

            match = self.rx_platform.search(data)
            if match:
                platform = match.group("data")

        return {"vendor": "Sencore", "platform": platform, "version": version}
