# ---------------------------------------------------------------------
# Fortinet.Fortigate.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import FortinetFortigateProfile


class Script(BaseGetVersion[FortinetFortigateProfile]):
    name = "Fortinet.Fortigate.get_version"
    cache = True

    rx_ver = re.compile(r"Version:\s+(?P<platform>\S+)\ (?P<version>\S+)", re.MULTILINE | re.DOTALL)
    rx_snmp_ver = re.compile(r"(?P<platform>\S+)\ (?P<version>\S+)")

    def execute_snmp(self) -> GetVersion:
        with suppress(self.snmp.TimeOutError):
            serial = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.11.1", cached=True)
            v = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.10.1", cached=True)
            match = self.re_search(self.rx_snmp_ver, v)
            return {
                "vendor": "Fortinet",
                "platform": match.group("platform"),
                "version": match.group("version"),
                "attributes": {"Serial Number": serial},
            }

    def execute_cli(self) -> GetVersion:
        v = self.cli("get system status")
        match = self.re_search(self.rx_ver, v)
        return {
            "vendor": "Fortinet",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
