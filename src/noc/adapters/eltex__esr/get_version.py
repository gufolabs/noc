# ---------------------------------------------------------------------
# Eltex.ESR.get_version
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

from .profile import EltexESRProfile


class Script(BaseGetVersion[EltexESRProfile]):
    name = "Eltex.ESR.get_version"
    cache = True

    rx_ver = re.compile(
        r"System type:\s+Eltex\s+(?P<platform>\S+)\s+.+\n"
        r"System name:\s+\S+\s*\n"
        r"Software version:\s+(?P<version>.+) \(date .+\n"
        r"Hardware version:\s+(?P<hardware>\S+)\s*\n"
        r"System uptime:.+\n"
        r"System MAC address:\s+\S+\s*\n"
        r"System serial number:\s+(?P<serial>\S+)\s*\n"
    )

    rx_ver_snmp = re.compile(r"^(?P<version>.*) \((date|\d+-\d+-\d+)")

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        c = self.scripts.get_system()
        match = self.ensure_search(self.rx_ver, c)
        return {
            "vendor": "Eltex",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {
                "HW version": match.group("hardware"),
                "Serial Number": match.group("serial"),
            },
        }

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        hw = self.snmp.get(mib["ENTITY-MIB::entPhysicalHardwareRev", 680000])
        version = self.snmp.get(mib["ENTITY-MIB::entPhysicalFirmwareRev", 680000])
        match = self.ensure_search(self.rx_ver_snmp, version)
        sn = self.snmp.get(mib["ENTITY-MIB::entPhysicalSerialNum", 680000])
        platform = self.snmp.get(mib["ENTITY-MIB::entPhysicalModelName", 680000])
        return {
            "vendor": "Eltex",
            "platform": f"ESR-{platform}",
            "version": match.group("version"),
            "attributes": {
                "HW version": hw,
                "Serial Number": sn,
            },
        }
