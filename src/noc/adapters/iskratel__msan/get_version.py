# ---------------------------------------------------------------------
# Iskratel.MSAN.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import IskratelMSANProfile


class Script(BaseGetVersion[IskratelMSANProfile]):
    name = "Iskratel.MSAN.get_version"
    cache = True

    rx_platform = re.compile(r"(Machine Model|Board Type)\.+\s+(?P<platform>.+)\n")
    rx_serial = re.compile(r"(Board Serial Number|Serial Number)\.+ (?P<serial>\S+)\n")

    rx_ver = re.compile(r"(Steer|Appl\.|Package)\s*Version\.+\s*(?P<version>\S+)")

    def execute_snmp(self, **kwargs) -> GetVersion:
        version = self.snmp.get("1.3.6.1.4.1.1332.1.1.5.1.3.1.0")
        return {
            "vendor": "Iskratel",
            "platform": "SGR",
            "version": version,
            # "attributes": {"Serial Number": serial},
        }

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show hardware", cached=True)
        match = self.rx_platform.search(v)
        if match:
            platform = match.group("platform")
        else:
            raise NotImplementedError
        match = self.rx_serial.search(v)
        if match:
            serial = match.group("serial")
        # 1.3.6.1.4.1.1332.1.1.5.1.3.11.1.3.1
        c = self.cli("show version")
        match = self.ensure_search(self.rx_ver, c)
        version = match.group("version")
        return {
            "vendor": "Iskratel",
            "platform": platform,
            "version": version,
            "attributes": {"Serial Number": serial},
        }
