# ---------------------------------------------------------------------
# Ericsson.SEOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EricssonSEOSProfile


class Script(BaseGetVersion[EricssonSEOSProfile]):
    name = "Ericsson.SEOS.get_version"
    cache = True

    rx_ver = re.compile(
        r"^Active SBL\s+:\s+CXP:\s+(?P<version>\S+.*)\s+"
        r"^Passive (?:NPU|SBL)\s+:\s+CXP:\s+[\S\s]+"
        r"^Active BNS\s+:\s+CXCR:\s+(?P<sw_backup>\S+.*)\s+"
        r"^Subrack\s+:\s+(?P<platform>\S+.*)\s+\-",
        re.MULTILINE,
    )

    def execute_snmp(self, **kwargs: Any) -> GetVersion | None:
        platform = self.snmp.get("1.3.6.1.2.1.1.1.0", cached=True)
        active_rev = self.snmp.get("1.3.6.1.4.1.193.81.2.7.1.3.0", cached=True)
        version = self.snmp.get(f"1.3.6.1.4.1.193.81.2.7.1.2.1.3.{active_rev}", cached=True)
        serial = self.snmp.get(f"1.3.6.1.4.1.193.81.2.7.1.2.1.2.{active_rev}", cached=True)
        return {
            "vendor": "Ericsson",
            "platform": platform.replace("Traffic Node", "TN").replace("Compact Node", "CN"),
            "version": version,
            "attributes": {"Serial Number": serial},
        }

    def execute_cli(self, **kwargs: Any) -> GetVersion | None:
        ver = self.cli("show version", cached=True)
        for match in self.rx_ver.finditer(ver):
            version = match.group("version")
            sw_backup = match.group("sw_backup")
            platform = match.group("platform")
            return {
                "vendor": "Ericsson",
                "platform": platform.replace("Traffic Node", "TN").replace("Compact Node", "CN"),
                "version": version.strip(),
                "attributes": {"sw_backup": sw_backup},
            }
