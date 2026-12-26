# ---------------------------------------------------------------------
# Intracom.UltraLink.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Puthon modules
# Python modules
import re

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import IntracomUltraLinkProfile


class Script(BaseGetVersion[IntracomUltraLinkProfile]):
    name = "Intracom.UltraLink.get_version"
    cache = True

    rx_ver = re.compile(r"^\s+System Version\s:\s(?P<version>\S+)$", re.MULTILINE)
    rx_plat = re.compile(r"^\s+Board Model\s:\s(?P<platform>\S+)$", re.MULTILINE)

    def execute_cli(self, **kwargs) -> GetVersion:
        cmd = self.cli("get system info")
        ver = self.ensure_search(self.rx_ver, cmd)
        plat = self.ensure_search(self.rx_plat, cmd)
        return {
            "vendor": "Intracom",
            "platform": plat.group("platform"),
            "version": ver.group("version"),
        }
