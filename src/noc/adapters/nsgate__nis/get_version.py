# ---------------------------------------------------------------------
# NSGATE.NIS.get_version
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

from .profile import NSGATENISProfile


class Script(BaseGetVersion[NSGATENISProfile]):
    name = "NSGATE.NIS.get_version"
    cache = True

    rx_industrial_platform = re.compile(
        r"Product\s+(?P<platform>\S+)\s+\S+\s*Version (?P<version>\S+) \(\S+ \S+\)",
        re.MULTILINE,
    )
    rx_platform = re.compile(r"^(?P<platform>NIS-\S+),")
    rx_version = re.compile(r"Version\s+(?P<version>\S+)")

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        v = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0])
        match_p = self.rx_platform.search(v)
        if not match_p:
            raise NotImplementedError
        match_v = self.rx_version.search(v)
        if match_v:
            version = match_v.group("version")
        else:
            version = ""
        return {
            "vendor": "NSGATE",
            "platform": match_p.group("platform"),
            "version": version,
        }
