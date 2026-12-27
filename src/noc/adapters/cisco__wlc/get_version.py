# ---------------------------------------------------------------------
# Cisco.WLC.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import CiscoWLCProfile

rx_ver = re.compile(r"^Product Version\.+\s+(?P<version>\S+)", re.MULTILINE | re.DOTALL)
rx_inv = re.compile(r"^PID:\s+(?P<platform>\S+)\,", re.MULTILINE | re.DOTALL)


class Script(BaseGetVersion[CiscoWLCProfile]):
    name = "Cisco.WLC.get_version"
    cache = True

    def execute_cli(self, **kwargs) -> GetVersion:
        v = self.cli("show sysinfo")
        match = self.ensure_search(rx_ver, v)
        version = match.group("version")
        v = self.cli("show inventory")
        match = self.ensure_search(rx_inv, v)
        platform = match.group("platform")
        return {"vendor": "Cisco", "platform": platform, "version": version}

    def execute_snmp(self, **kwargs) -> GetVersion:
        version = self.snmp.get(mib["AIRESPACE-SWITCHING-MIB::agentInventoryProductVersion", 0])
        platform = self.snmp.get(mib["AIRESPACE-SWITCHING-MIB::agentInventoryMachineModel", 0])
        return {"vendor": "Cisco", "platform": platform, "version": version}
