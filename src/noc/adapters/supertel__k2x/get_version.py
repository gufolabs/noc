# ---------------------------------------------------------------------
# Supertel.K2X.get_version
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

from .profile import SupertelK2XProfile


class Script(BaseGetVersion[SupertelK2XProfile]):
    name = "Supertel.K2X.get_version"
    cache = True

    rx_version = re.compile(r"^SW version\s+(?P<version>\S+)", re.MULTILINE)
    rx_bootprom = re.compile(r"^Boot version\s+(?P<bootprom>\S+)", re.MULTILINE)
    rx_hardware = re.compile(r"^HW version\s+(?P<hardware>\S+)$", re.MULTILINE)

    rx_serial = re.compile(r"^Serial number\s*:\s*(?P<serial>\S+)$", re.MULTILINE)
    rx_platform = re.compile(r"^System Object ID:\s+(?P<platform>\S+)$", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                platform = self.snmp.get("1.3.6.1.2.1.1.2.0", cached=True)
                platform = self.profile.platforms[platform.split(".")[8]]
                version = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.10.67108992", cached=True)
                bootprom = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.9.67108992", cached=True)
                hardware = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.8.67108992", cached=True)
                serial = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.11.67108992", cached=True)
                return {
                    "vendor": "Supertel",
                    "platform": platform,
                    "version": version,
                    "attributes": {
                        "Boot PROM": bootprom,
                        "HW version": hardware,
                        "Serial Number": serial,
                    },
                }

        # Fallback to CLI
        plat = self.cli("show system", cached=True)
        match = self.ensure_search(self.rx_platform, plat)
        platform = match.group("platform")
        platform = self.profile.platforms[platform.split(".")[8]]

        ver = self.cli("show version", cached=True)
        version = self.ensure_search(self.rx_version, ver)
        bootprom = self.ensure_search(self.rx_bootprom, ver)
        hardware = self.ensure_search(self.rx_hardware, ver)

        serial = self.cli("show system id", cached=True)
        serial = self.ensure_search(self.rx_serial, serial)

        return {
            "vendor": "Supertel",
            "platform": platform,
            "version": version.group("version"),
            "attributes": {
                "Boot PROM": bootprom.group("bootprom"),
                "HW version": hardware.group("hardware"),
                "Serial Number": serial.group("serial"),
            },
        }
