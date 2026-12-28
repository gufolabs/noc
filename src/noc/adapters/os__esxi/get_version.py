# ---------------------------------------------------------------------
# OS.ESXi.get_version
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

from .profile import OSESXiProfile


class Script(BaseGetVersion[OSESXiProfile]):
    name = "OS.ESXi.get_version"
    cache = True
    rx_ver = re.compile(r"(?P<version>\S+)\s+(?P<platform>\S+)")
    rx_ver_snmp = re.compile(r"VMware (?P<platform>\S+)\s+(?P<version>.*) V")

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        match = self.ensure_search(self.rx_ver, self.cli("uname -m -r"))
        return {
            "vendor": "VmWare",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }

    def execute_snmp(self, **kwargs) -> GetVersion:
        platform = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0], cached=True)
        match = self.ensure_search(self.rx_ver_snmp, platform)
        return {
            "vendor": "VmWare",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
