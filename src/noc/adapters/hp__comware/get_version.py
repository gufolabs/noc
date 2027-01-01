# ---------------------------------------------------------------------
# HP.Comware.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib
from noc.core.snmp.error import SNMPError

from .profile import HPComwareProfile


class Script(BaseGetVersion[HPComwareProfile]):
    name = "HP.Comware.get_version"
    cache = True

    rx_version = re.compile(
        r"^(?P<vendor>HP|HPE|)\s*(?P<ver>\S+) Software, Version (?P<version>.+)$", re.MULTILINE
    )
    rx_devinfo_HP = re.compile(
        r"^Slot 1:\nDEVICE_NAME\s+:\s+(?P<platform>[A-Z,0-9a-z\- ]+)(\s+.+?\n|)\n"
        r"DEVICE_SERIAL_NUMBER\s+:\s+(?P<serial>\S+)\n",
        re.MULTILINE,
    )
    rx_devinfo_HPE = re.compile(
        r"\s+Slot \d+(\s+\S+\s+\d+|):\n"
        r"DEVICE_NAME\s+:\s+(?P<platform>[A-Z0-9a-z \-+]+)\n"
        r"DEVICE_SERIAL_NUMBER\s+:\s+(?P<serial>\S+)\n",
        re.MULTILINE,
    )

    rx_snmp_sw_version = re.compile(r"Software Version (?P<version>(?:\d+.?)+),?")
    rx_snmp_platform = re.compile(r"(?:HPE\s+)?(?P<platform>.+Switch)")

    def execute_cli(self, **kwargs) -> GetVersion:
        platform = "Comware"
        version = "Unknown"
        s = ""

        v = self.cli("display version")
        match = self.rx_version.search(v)
        if match:
            version = match.group("version")
            ver = match.group("ver")
            vendor = match.group("vendor") or "HP"
        if ver == "Comware":
            with suppress(self.CLISyntaxError):
                v = self.cli("display device manuinfo", cached=True)
                if vendor == "HP":
                    match = self.rx_devinfo_HP.search(v)
                    if match:
                        platform = match.group("platform")
                        s = match.group("serial")
                if vendor == "HPE":
                    match = self.rx_devinfo_HPE.search(v)
                    if match:
                        platform = match.group("platform")
                        s = match.group("serial")
        r = {"vendor": vendor, "platform": platform.strip(), "version": version, "attributes": {}}
        if not s and self.has_snmp():
            with suppress(TimeoutError, SNMPError):
                for oid, s in self.snmp.getnext(mib["ENTITY-MIB::entPhysicalSerialNum"]):
                    if s:
                        break
        if s:
            r["attributes"]["Serial Number"] = s
        return cast("GetVersion", r)

    def execute_snmp(self, **kwargs) -> GetVersion:
        v = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0], cached=True)
        # v, _ = v.splitlines()
        match = self.rx_snmp_sw_version.search(v)
        if match:
            version = match.group("version")
        match = self.rx_snmp_platform.search(v)
        if match:
            platform = match.group("platform")
        return {
            "vendor": "HP",
            "platform": platform.strip(),
            "version": version.strip(", "),
            "attributes": {},
        }
