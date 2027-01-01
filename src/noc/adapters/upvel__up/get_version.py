# ---------------------------------------------------------------------
# Upvel.UP.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import UpvelUPProfile


class Script(BaseGetVersion[UpvelUPProfile]):
    name = "Upvel.UP.get_version"
    cache = True

    rx_platform = re.compile(r"^\s*Model Name\s+: (?P<platform>\S+).*\n", re.MULTILINE)
    rx_version = re.compile(
        r"^\s*Software Version\s+: \S+ \(standalone\)( dev-build by)? (?P<version>.+)\n",
        re.MULTILINE,
    )
    rx_image = re.compile(r"^\s*Image\s+: (?P<image>\S+.dat)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        r = {
            "vendor": "Upvel",
            "platform": self.ensure_search(self.rx_platform, v).group("platform"),
            "version": self.ensure_search(self.rx_version, v).group("version"),
        }
        match = self.rx_image.search(v)
        if match:
            r["image"] = match.group("image")
        return cast("GetVersion", r)
