# ---------------------------------------------------------------------
# Ruckus.ZoneDirector.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import RuckusZoneDirectorProfile


class Script(BaseGetVersion[RuckusZoneDirectorProfile]):
    name = "Ruckus.ZoneDirector.get_version"
    cache = True

    rx_ver = re.compile(r"\s*Version=\s+(?P<version>\S+).+\n", re.MULTILINE)
    rx_platform = re.compile(r"^\s*Model=\s+(?P<platform>\S+)\s*\n", re.MULTILINE)
    rx_serial = re.compile(r"^\s*Serial Number=\s+(?P<serial>\S+)\s*\n", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        ver = self.cli("show sysinfo", cached=True)
        # print (ver)
        match = self.ensure_search(self.rx_ver, ver)
        pmatch = self.ensure_search(self.rx_platform, ver)
        smatch = self.ensure_search(self.rx_serial, ver)
        return {
            "vendor": "Ruckus",
            "platform": pmatch.group("platform"),
            "version": match.group("version"),
            "attributes": {"Serial Number": smatch.group("serial")},
        }
