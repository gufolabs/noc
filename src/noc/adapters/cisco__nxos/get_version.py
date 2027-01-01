# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.snmp.error import SNMPError

from .profile import CiscoNXOSProfile


class Script(BaseGetVersion[CiscoNXOSProfile]):
    name = "Cisco.NXOS.get_version"
    cache = True
    rx_ver = re.compile(
        r"^Cisco Nexus Operating System \(NX-OS\) Software.+?"
        r"Software.+?(?:system|NXOS):\s+version\s+"
        r"(?P<version>\S+).+?Hardware\s+cisco\s+\S+\s+(?P<platform>\S+)",
        re.MULTILINE | re.DOTALL,
    )
    rx_item = re.compile(
        r"^NAME: \"(?P<name>[^\"]+)\",\s+DESCR: \"(?P<descr>[^\"]+)\"\s*\n"
        r"PID:\s+(?P<pid>\S*)\s*,\s+VID:\s+(?P<vid>\S*)\s*,\s+SN: (?P<serial>\S+)",
        re.MULTILINE,
    )
    rx_snmp_ver = re.compile(r"^Cisco NX-OS\(tm\) .*?Version (?P<version>[^,]+),", re.IGNORECASE)
    rx_snmp_platform = re.compile(r"^Nexus\s+(?P<platform>\S+).+Chassis$", re.IGNORECASE)
    rx_snmp_platform1 = re.compile(r"^(?P<platform>N\dK-C\d\d\d\d\S+)$")

    def execute_snmp(self, **kwargs) -> GetVersion:
        r = {"vendor": "Cisco", "version": "Unsupported", "platform": "Unsupported"}
        try:
            v = self.snmp.get("1.3.6.1.2.1.1.1.0")  # sysDescr.0
            match = self.ensure_search(self.rx_snmp_ver, v)
            r["version"] = match.group("version")
            # Get platform via ENTITY-MIB
            # ENTITY-MIB::entPhysicalName
            for oid, v in self.snmp.getnext("1.3.6.1.2.1.47.1.1.1.1.7"):
                match = self.rx_snmp_platform.match(v)
                if match:
                    r["platform"] = match.group("platform")
                    break
                match = self.rx_snmp_platform1.match(v)
                if match:
                    r["platform"] = match.group("platform")
                    break
            return cast("GetVersion", r)
        except (TimeoutError, SNMPError) as e:
            raise self.NotSupportedError from e

    def execute_cli(self, **kwargs) -> GetVersion:
        r = {"vendor": "Cisco", "version": "Unsupported", "platform": "Unsupported"}
        v = self.cli("show version | no-more")
        match = self.rx_ver.search(v)
        if match:
            r["version"] = match.group("version")
        # Use first chassis PID from inventory for platform
        try:
            v = self.cli("show inventory chassis | no-more")
        except self.CLISyntaxError:
            v = self.cli("show inventory | no-more")
        for match in self.rx_item.finditer(v):
            r["platform"] = match.group("pid")
            r["attributes"] = {}
            r["attributes"]["Serial Number"] = match.group("serial")
            break
        return cast("GetVersion", r)
