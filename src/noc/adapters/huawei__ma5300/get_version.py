# ---------------------------------------------------------------------
# Huawei.MA5300.get_version
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import HuaweiMA5300Profile

# NOC Modules


class Script(BaseGetVersion[HuaweiMA5300Profile]):
    name = "Huawei.MA5300.get_version"
    cache = True
    always_prefer = "S"

    rx_platform = re.compile(r"SmartAX (?P<platform>\S+) \S+")
    rx_ver = re.compile(r"Version (?P<version>\S+)")

    def execute_snmp(self, **kwargs) -> GetVersion:
        # slot number
        slots_count = self.snmp.get(mib["HUAWEI-DEVICE-MIB::hwSlots", 0])
        version = self.snmp.get(mib["HUAWEI-DEVICE-MIB::hwSysVersion", 0])
        platform = self.snmp.get(mib["HUAWEI-DEVICE-MIB::hwFrameDesc", 0])
        if slots_count == 8:
            platform = "MA5303"
        elif slots_count == 16:
            platform = "MA5300"
        return {"vendor": "Huawei", "platform": platform, "version": version}

    def execute_cli(self, **kwargs) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        version = match.group("version")
        match = self.ensure_search(self.rx_platform, v)
        platform = match.group("platform")
        return {"vendor": "Huawei", "platform": platform, "version": version}
