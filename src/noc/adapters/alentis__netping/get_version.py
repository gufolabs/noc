# ---------------------------------------------------------------------
# Alentis.NetPing.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import AlentisNetPingProfile


class Script(BaseGetVersion[AlentisNetPingProfile]):
    name = "Alentis.NetPing.get_version"
    cache = True

    rx_snmp = re.compile(r"^(?P<platform>\S+), FW v(?P<version>\S+)$")

    rx_plat = re.compile(r"^var devname='(?P<platform>.+)';$", re.MULTILINE)

    rx_ver = re.compile(r"^var fwver='v(?P<version>\S+)';$", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                ver = self.snmp.get("1.3.6.1.2.1.1.1.0", cached=True)
                match = self.rx_snmp.search(ver)
                if match:
                    platform = match.group("platform")
                    version = match.group("version")
                return {"vendor": "Alentis", "platform": platform, "version": version}

        # Fallback to HTTP
        data = self.http.get("/devname.cgi")
        match = self.ensure_search(self.rx_plat, data)
        platform = match.group("platform")
        match = self.ensure_search(self.rx_ver, data)
        version = match.group("version")

        data = self.profile.var_data(self, "/setup_get.cgi")

        return {
            "vendor": "Alentis",
            "platform": platform,
            "version": version,
            "attributes": {"Serial Number": data["serialnum"]},
        }
