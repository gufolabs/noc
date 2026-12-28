# ---------------------------------------------------------------------
# VyOS.VyOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import VyOSVyOSProfile


class Script(BaseGetVersion[VyOSVyOSProfile]):
    name = "VyOS.VyOS.get_version"
    cache = True

    rx_ver = re.compile(r"^Version:\s+VyOS (?P<version>\d+\S+)", re.MULTILINE)
    rx_platform = re.compile(r"^Architecture:\s+(?P<platform>\S+)", re.MULTILINE)
    rx_snmp_ver = re.compile(r"^VyOS\s+(?P<version>\d+\S+)$")

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        v = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0])
        match = self.ensure_search(self.rx_snmp_ver, v)
        version = match.group("version")
        # Temporary hardcode `platform`
        return {"vendor": "VyOS", "platform": "x86_64", "version": version}

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version")
        match = self.ensure_search(self.rx_ver, v)
        version = match.group("version")
        match = self.ensure_search(self.rx_platform, v)
        platform = match.group("platform")
        return {"vendor": "VyOS", "platform": platform, "version": version}
