# ---------------------------------------------------------------------
# Extreme.ISW.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ExtremeISWProfile


class Script(BaseGetVersion[ExtremeISWProfile]):
    name = "Extreme.ISW.get_version"
    cache = True

    rx_platform = re.compile(r"^Product\s+:\s+(?P<platform>.+),.+", re.MULTILINE)
    rx_version = re.compile(r"^Software Version\s+:\s+(?P<version>\S+)", re.MULTILINE)
    rx_image = re.compile(r"Image\s+:\s+(?P<image>\S+)\s\(primary\)", re.MULTILINE)
    rx_active_slot = re.compile(r"^\*\S+\s[\d-]+\s(?P<slot_num>[\d-])", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        platform = self.ensure_search(self.rx_platform, v).group("platform")
        version = self.ensure_search(self.rx_version, v).group("version")
        image = self.ensure_search(self.rx_image, v).group("image")
        return {"vendor": "Extreme", "platform": platform, "version": version, "image": image}
