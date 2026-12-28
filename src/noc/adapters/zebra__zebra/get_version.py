# ---------------------------------------------------------------------
# Zebra.Zebra.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ZebraZebraProfile


class Script(BaseGetVersion[ZebraZebraProfile]):
    name = "Zebra.Zebra.get_version"
    cache = True

    rx_ver = re.compile(r"^(?P<platfrom>\S+)\s+(?P<version>\S+)\s+", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        return {
            "vendor": "Zebra",
            "platform": match.group("platfrom"),
            "version": match.group("version"),
        }
