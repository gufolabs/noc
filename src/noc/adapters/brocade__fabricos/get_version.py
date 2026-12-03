# ---------------------------------------------------------------------
# Brocade.FabricOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import BrocadeFabricOSProfile

rx_version = re.compile(r"Fabric OS:\s+v?(?P<version>\S+)", re.MULTILINE)
rx_platform = re.compile(r"^Part Num:\s+(?P<platform>\S+)", re.MULTILINE)


class Script(BaseGetVersion[BrocadeFabricOSProfile]):
    name = "Brocade.FabricOS.get_version"
    cache = True

    def execute(self) -> GetVersion:
        v = self.cli("version")
        vm = rx_version.search(v)
        v = self.cli("chassisshow")
        cm = rx_platform.search(v)
        return {
            "vendor": "Brocade",
            "platform": cm.group("platform"),
            "version": vm.group("version"),
        }
