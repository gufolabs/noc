# ---------------------------------------------------------------------
# Mellanox.Onyx.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import MellanoxOnyxProfile


class Script(BaseGetVersion[MellanoxOnyxProfile]):
    name = "Mellanox.Onyx.get_version"
    cache = True

    rx_platform = re.compile(
        r"^CHASSIS\s+(?P<platform>\S+)\s+(?P<serial>\S+)\s+\S+\s+(?P<hardware>\S+)", re.MULTILINE
    )
    rx_version = re.compile(r"^Product release:\s+(?P<version>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show inventory", cached=True)
        match = self.ensure_search(self.rx_platform, v)
        r = {
            "vendor": "Mellanox",
            "platform": match.group("platform"),
            "attributes": {
                "HW version": match.group("hardware"),
                "Serial Number": match.group("serial"),
            },
        }
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_version, v)
        r["version"] = match.group("version")
        return cast("GetVersion", r)
