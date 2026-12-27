# ---------------------------------------------------------------------
# TPLink.T2600G.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import TPLinkT2600GProfile

rx_platform = re.compile(r"\s+Hardware Version\s+- (?P<platform>.+?)\n")
rx_version = re.compile(r"\s+Software Version\s+- (?P<version>.+?)\n")


class Script(BaseGetVersion[TPLinkT2600GProfile]):
    name = "TPLink.T2600G.get_version"
    cache = True

    def execute_snmp(self, **kwargs) -> GetVersion:
        v = self.snmp.get("1.3.6.1.4.1.11863.6.1.1.5.0")
        platform, version = v.split()
        version = self.snmp.get("1.3.6.1.4.1.11863.6.1.1.6.0")
        serial = self.snmp.get("1.3.6.1.4.1.11863.6.1.1.8.0")
        return {
            "vendor": "TPLink",
            "platform": platform,
            "version": version,
            "attributes": {"Serial Number": serial},
        }

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        ver = self.cli("show system-info", cached=True)
        match = self.ensure_search(rx_platform, ver)
        platform = match.group("platform")
        match = self.ensure_search(rx_version, ver)
        version = match.group("version")

        return {"vendor": "TPLink", "platform": platform, "version": version}
