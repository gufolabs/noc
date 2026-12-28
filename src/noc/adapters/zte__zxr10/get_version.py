# ---------------------------------------------------------------------
# ZTE.ZXR10.get_version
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

from .profile import ZTEZXR10Profile

# re modules


class Script(BaseGetVersion[ZTEZXR10Profile]):
    name = "ZTE.ZXR10.get_version"
    cache = True
    always_prefer = "S"

    rx_ver = re.compile(
        r"^(?P<platform>.+?) Software, Version.*? (?P<version>\S+),.+ ROS Version (?P<ros>[^,].+?)System",
        re.MULTILINE | re.DOTALL,
    )
    rx_snmp_ver1 = re.compile(
        r"ROS Version (?P<ros>.+?) (?P<platform>.+?) Software, Version.*? (?P<version>\S+),? Copyright"
    )
    rx_snmp_ver2 = re.compile(r"ZTE Ethernet Switch\s+(?P<platform>.+?), Version: (?P<version>\S+)")

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        v = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0], cached=True)
        match = self.rx_snmp_ver1.search(v)
        if not match:
            match = self.ensure_search(self.rx_snmp_ver2, v)
        platform = match.group("platform")
        if platform.startswith("ZXR10 ") or platform.startswith("ZXPON "):
            platform = platform[6:]
        return {"vendor": "ZTE", "platform": platform, "version": match.group("version")}

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version software")
        match = self.ensure_search(self.rx_ver, v)
        platform = match.group("platform")
        if platform.startswith("ZXR10 ") or platform.startswith("ZXPON "):
            platform = platform[6:]
        return {"vendor": "ZTE", "platform": platform, "version": match.group("version")}
