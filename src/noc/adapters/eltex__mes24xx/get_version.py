# ---------------------------------------------------------------------
# Eltex.MES24xx.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EltexMES24xxProfile


class Script(BaseGetVersion[EltexMES24xxProfile]):
    name = "Eltex.MES24xx.get_version"
    cache = True

    rx_version = re.compile(
        r"^Hardware Version\s+: (?P<hardware>\S+)\s*\n"
        r"^Software Version\s+: (?P<version>\S+)\s*\n"
        r"^Firmware Version\s+: (?P<bootprom>\S+)\s*\n"
        r"(^\s*\n)?"
        r"^Hardware Serial Number\s+: (?P<serial>\S+)\s*\n"
        r"(^Switch Base MAC Address\s+:.+\n)?"
        r"^Software Serial Number\s+:.*\n"
        r"^System Contact\s+:.*\n"
        r"^System Name\s+:.*\n"
        r"^System Location\s+:.*\n"
        r"^System Description\s+: (?P<platform>\S+) .+\n",
        re.MULTILINE,
    )

    def execute_snmp(self, **kwargs) -> GetVersion:
        # MES2408C AC 10-port 1G Managed Switch
        x = self.snmp.get("1.3.6.1.2.1.1.1.0")
        platform, _ = x.split(None, 1)
        ver = self.snmp.get("1.3.6.1.4.1.2076.81.1.3.0")
        hw_ver = self.snmp.get("1.3.6.1.4.1.2076.81.1.2.0")
        serial = self.snmp.get("1.3.6.1.4.1.2076.81.1.120.0")

        return {
            "vendor": "Eltex",
            "platform": platform,
            "version": ver,
            "attributes": {"Serial Number": serial, "HW version": hw_ver},
        }

    def execute_cli(self, **kwargs) -> GetVersion:
        ver = self.cli("show system information", cached=True)
        match = self.ensure_search(self.rx_version, ver)
        return {
            "vendor": "Eltex",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {
                "Serial Number": match.group("serial"),
                "Boot PROM": match.group("bootprom"),
                "HW version": match.group("hardware"),
            },
        }
