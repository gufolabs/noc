# ----------------------------------------------------------------------
# UTST.OMN.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import UTSTONUProfile


class Script(BaseGetVersion[UTSTONUProfile]):
    name = "UTST.ONU.get_version"
    cache = True

    rx_platform = re.compile(r"^sysName\s+:\s(?P<platform>\S+)?", re.MULTILINE)

    rx_ver = re.compile(r"SW\s+software\sVer\s:\s(?P<version>\S+)?", re.MULTILINE)
    rx_ver2 = re.compile(r"^(?P<version>\S+\s\S+\s\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        cmd = self.cli("show system")
        match = self.rx_platform.search(cmd)
        if not match:
            platform = "ONU2004"
        else:
            platform = match.group("platform")
        vcmd = self.cli("show version")
        match = self.rx_ver.search(vcmd)
        if not match:
            match = self.ensure_search(self.rx_ver2, vcmd)
        version = match.group("version")
        return {"vendor": "UTST", "platform": platform, "version": version}
