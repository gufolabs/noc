# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import JuniperJUNOSProfile


class Script(BaseGetVersion[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_version"
    cache = True

    rx_ver = re.compile(r"^Model:\s+(?P<platform>\S+)\s*\n^Junos: (?P<version>\S+\d)", re.MULTILINE)
    rx_ver2 = re.compile(
        r"^Model:\s+(?P<platform>\S+)\s*\n^JUNOS .*? \[(?P<version>\S+)\]", re.MULTILINE
    )
    # JUNOS .*? \[(?P<version>[^\]]+)\]",
    rx_snmp_ver = re.compile(
        r"Juniper Networks, Inc.\s+(?P<platform>\S+).+?JUNOS\s+(?P<version>\S+\d)"
    )
    rx_serial = re.compile(r"Chassis\s+(?P<serial>\w+)\s", re.MULTILINE)

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        v = self.snmp.get(mib["SNMPv2-MIB::sysDescr.0"], cached=True)
        match = self.rx_snmp_ver.search(v)
        if match:
            version = match.group("version")
            platform = match.group("platform")
        else:
            version = self.snmp.get(
                mib["JUNIPER-VIRTUALCHASSIS-MIB::jnxVirtualChassisMemberSWVersion", 0]
            )
            platform = self.snmp.get(
                mib["JUNIPER-VIRTUALCHASSIS-MIB::jnxVirtualChassisMemberModel", 0]
            )
        r = {
            "vendor": "Juniper",
            "platform": platform,
            "version": version,
            "attributes": {},
        }
        serial = self.snmp.get(mib["ENTITY-MIB::entPhysicalSerialNum", 1])
        if v:
            r["attributes"]["Serial Number"] = serial
        hw = self.snmp.get(mib["ENTITY-MIB::entPhysicalHardwareRev", 1])
        if hw:
            r["attributes"]["HW version"] = hw
        return cast("GetVersion", r)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version")
        match = self.rx_ver.search(v)
        if not match:
            match = self.ensure_search(self.rx_ver2, v)
        r = {
            "vendor": "Juniper",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
        with suppress(self.CLISyntaxError):
            s = self.cli("show chassis hardware", cached=True)
            match_ser = self.rx_serial.search(s)
            if match_ser:
                r["attributes"] = {}
                r["attributes"]["Serial Number"] = match_ser.group("serial")
        return cast("GetVersion", r)
