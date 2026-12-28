# ---------------------------------------------------------------------
# Brocade.ADX.get_version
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

from .profile import BrocadeADXProfile


class Script(BaseGetVersion[BrocadeADXProfile]):
    name = "Brocade.ADX.get_version"
    cache = True

    rx_ver = re.compile(
        r"System Version (?P<version>[^\s,]+)\s(?:.*)"
        r"Type\:\s+(?P<platform>.+?)"
        r"(?:\s+Backplane Serial .+)",
        re.MULTILINE | re.DOTALL,
    )

    rx_snmp_ver = re.compile(
        r"^(?:Brocade Communications Systems, Inc.) (?P<platform>.+?) "
        r"TrafficWork Version (?P<version>[^,]+)"
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        if self.snmp and self.access_profile.snmp_ro:
            with suppress(TimeoutError):
                v = self.snmp.get("1.3.6.1.2.1.1.1.0", cached=True)
                if v:
                    match = self.ensure_search(self.rx_snmp_ver, v)
                    platform = match.group("platform")
                    return {
                        "vendor": "Brocade",
                        "platform": match.group("platform"),
                        "version": match.group("version"),
                    }
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        platform = match.group("platform")
        return {"vendor": "Brocade", "platform": platform, "version": match.group("version")}
