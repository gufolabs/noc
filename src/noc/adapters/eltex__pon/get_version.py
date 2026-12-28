# ---------------------------------------------------------------------
# Eltex.PON.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EltexPONProfile


class Script(BaseGetVersion[EltexPONProfile]):
    name = "Eltex.PON.get_version"
    cache = True

    rx_platform = re.compile(
        r"^Device type:\s+(?P<platform>\S+).Hardware revision:\s+"
        r"(?P<hardware>\S+).Serial number:\s+(?P<serial>\S+)$",
        re.MULTILINE | re.DOTALL,
    )

    rx_version = re.compile(r"^Eltex PON software version\s+(?P<version>\S+\s+build\s+\d+)")
    platforms = {"10": "PON-8X"}

    def execute(self, **kwargs: Any) -> GetVersion:
        """
        # Try SNMP first
        if self.has_snmp():
            try:
                platform = self.snmp.get("1.3.6.1.2.1.1.2.0", cached=True)
                platform = platform.split('.')[8]
                platform = self.platforms.get(platform.split(')')[0])
                version = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.10.67108992",
                                        cached=True)
                bootprom = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.9.67108992",
                                         cached=True)
                hardware = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.8.67108992",
                                         cached=True)
                serial = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.11.67108992",
                                       cached=True)
                return {
                        "vendor": "Eltex",
                        "platform": platform,
                        "version": version,
                        "attributes": {
                            "Boot PROM": bootprom,
                            "HW version": hardware,
                            "Serial Number": serial
                            }
                        }
            except TimeoutError:
                pass
        """

        # Fallback to CLI
        plat = self.cli("show factory settings", cached=True)
        match = self.ensure_search(self.rx_platform, plat)
        platform = match.group("platform")
        hardware = match.group("hardware")
        serial = match.group("serial")

        ver = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_version, ver)
        version = match.group("version")

        return {
            "vendor": "Eltex",
            "platform": platform,
            "version": version,
            "attributes": {"HW version": hardware, "Serial Number": serial},
        }
