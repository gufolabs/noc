# ---------------------------------------------------------------------
# Cisco.IOSXR.get_version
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

from .profile import CiscoIOSXRProfile


class Script(BaseGetVersion[CiscoIOSXRProfile]):
    name = "Cisco.IOSXR.get_version"
    cache = True

    rx_ver = re.compile(
        r"^Cisco IOS XR Software, Version\s+(?P<version>\S+)\[\S+\].+"
        r"cisco\s+(?P<platform>\S+)(?: Series)? \([^)]+\) processor with \d+",
        re.MULTILINE | re.DOTALL,
    )
    rx_ver2 = re.compile(
        r"^Cisco IOS XR Software, Version\s+(?P<version>\d\S+).+"
        r"cisco\s+(?P<platform>\S+) \(\) processor",
        re.MULTILINE | re.DOTALL,
    )
    rx_snmp_ver = re.compile(
        r"Cisco IOS XR Software \(Cisco (?P<platform>\S+)\s+\w+\).+\s+"
        r"Version\s+(?P<version>\S+)\[\S+\]"
    )
    rx_snmp_ver2 = re.compile(
        r"Cisco IOS XR Software \((?:Cisco )?(?P<platform>\S+)\),\s+Version\s+"
        r"(?P<version>\d\S+)"
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        if self.has_snmp():
            with suppress(TimeoutError):
                v = self.snmp.get("1.3.6.1.2.1.1.1.0", cached=True)  # sysDescr.0
                match = self.rx_snmp_ver.search(v)
                if not match:
                    match = self.ensure_search(self.rx_snmp_ver2, v)
                return {
                    "vendor": "Cisco",
                    "platform": match.group("platform"),
                    "version": match.group("version"),
                }
        v = self.cli("show version", cached=True)
        match = self.rx_ver.search(v)
        if not match:
            match = self.ensure_search(self.rx_ver2, v)
        return {
            "vendor": "Cisco",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
