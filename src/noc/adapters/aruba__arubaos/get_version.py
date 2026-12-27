# ---------------------------------------------------------------------
# Aruba.ArubaOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ArubaArubaOSProfile


class Script(BaseGetVersion[ArubaArubaOSProfile]):
    name = "Aruba.ArubaOS.get_version"
    cache = True

    rx_ver = re.compile(
        r"ArubaOS \(MODEL: (?P<platform>.+?)\), Version (?P<version>\S+)", re.MULTILINE | re.DOTALL
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        return {
            "vendor": "Aruba",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
