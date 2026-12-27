# ---------------------------------------------------------------------
# Brocade.FabricOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.text import ensure_search

from .profile import BrocadeFabricOSProfile

rx_version = re.compile(r"Fabric OS:\s+v?(?P<version>\S+)", re.MULTILINE)
rx_platform = re.compile(r"^Part Num:\s+(?P<platform>\S+)", re.MULTILINE)


class Script(BaseGetVersion[BrocadeFabricOSProfile]):
    name = "Brocade.FabricOS.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("version")
        vm = ensure_search(rx_version, v)
        v = self.cli("chassisshow")
        cm = ensure_search(rx_platform, v)
        return {
            "vendor": "Brocade",
            "platform": cm.group("platform"),
            "version": vm.group("version"),
        }
