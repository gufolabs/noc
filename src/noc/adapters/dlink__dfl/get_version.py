# ---------------------------------------------------------------------
# DLink.DFL.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import DLinkDFLProfile


class Script(BaseGetVersion[DLinkDFLProfile]):
    name = "DLink.DFL.get_version"
    cache = True
    rx_ver = re.compile(
        r"^D-Link Firewall (?P<version>\S+)", re.MULTILINE | re.DOTALL | re.IGNORECASE
    )
    rx_dev = re.compile(r"^\s+Name:\s+(?P<platform>\S+)", re.MULTILINE | re.DOTALL | re.IGNORECASE)

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("about", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        version = match.group("version")
        v = self.cli("show Device", cached=True)
        match = self.ensure_search(self.rx_dev, v)
        platform = match.group("platform")

        return {"vendor": "DLink", "platform": platform, "version": version}
