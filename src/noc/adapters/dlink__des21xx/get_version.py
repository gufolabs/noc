# ---------------------------------------------------------------------
# DLink.DES21xx.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import DLinkDES21xxProfile


class Script(BaseGetVersion[DLinkDES21xxProfile]):
    name = "DLink.DES21xx.get_version"
    cache = True
    rx_ver = re.compile(
        r"Product Name:(?P<platform>\S+).+Firmware Version:(?P<version>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        match = self.ensure_search(self.rx_ver, self.cli("show switch"))
        return {
            "vendor": "DLink",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
