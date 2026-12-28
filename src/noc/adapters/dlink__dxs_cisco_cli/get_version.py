# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.get_version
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

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseGetVersion[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.get_version"
    cache = True
    rx_ver = re.compile(
        r"System description\s+:\s+(?P<platform>\S+).+System hardware version"
        r"\s+:\s+(?P<hversion>\S+?),?\s+System software version"
        r"\s+:\s+v(?P<version>\S+?),?\s+Release\(\d+\)",
        re.MULTILINE | re.DOTALL,
    )
    rx_ver1 = re.compile(
        r"^(?P<platform>D\S+)\s+System Version\s*.+?"
        r"Backplane H/W version:(?P<hversion>\S+)\s+.+?"
        r"Serial#:(?P<serial>\S+)\s*\n",
        re.MULTILINE | re.DOTALL,
    )
    rx_ver2 = re.compile(
        r"Bootloader:\s+(?P<bootprom>\S+)\s*\n\s+Runtime:\s+(?P<version>\S+)",
        re.MULTILINE | re.DOTALL,
    )
    rx_snmp = re.compile(r"\d+", re.MULTILINE | re.DOTALL)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        c = self.cli("show version", cached=True)
        match = self.rx_ver.search(c)
        if match:
            snmp_sn = (
                self.snmp.get(mib["ENTITY-MIB::entPhysicalSerialNum.1"])
                if self.has_snmp()
                else None
            )
            if snmp_sn is not None:
                snmp_sn = self.ensure_search(self.rx_snmp, snmp_sn).group(0)
            return {
                "vendor": "DLink",
                "platform": match.group("platform"),
                "version": match.group("version"),
                "attributes": {"HW version": match.group("hversion"), "Serial Number": snmp_sn},
            }
        match = self.rx_ver1.search(c)
        if match:
            match1 = self.ensure_search(self.rx_ver2, c)
            return {
                "vendor": "DLink",
                "platform": match.group("platform"),
                "version": match1.group("version"),
                "attributes": {
                    "Boot PROM": match1.group("bootprom"),
                    "HW version": match.group("hversion"),
                    "Serial Number": match.group("serial"),
                },
            }
        raise self.NotSupportedError
