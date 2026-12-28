# ---------------------------------------------------------------------
# Opticin.OS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import OpticinOSProfile

# NOC Modules


class Script(BaseGetVersion[OpticinOSProfile]):
    name = "Opticin.OS.get_version"
    cache = True

    # Main dispatcher
    def execute(self, **kwargs: Any) -> GetVersion:
        try:
            s = self.cli("show version", cached=True)
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        return self.get_version(s, None)

    # 35xx
    rx_ver = re.compile(
        r"^\s*The system fireware version is\s+:\s*\n\s+(?P<platform>.+?)-V(?P<version>\S+)EN,",
        re.MULTILINE | re.IGNORECASE,
    )

    def get_version(self, show_system, version):
        # Vendor default
        vendor = "Opticin"
        # Detect version & platform
        if not version:
            v = self.cli("show version", cached=True)
            match = self.ensure_search(self.rx_ver, v)
            version = match.group("version")
            platform = match.group("platform")
        else:
            raise self.NotSupportedError(platform)
        return {"vendor": vendor, "platform": platform, "version": version, "attributes": {}}
