# ---------------------------------------------------------------------
# Enterasys.EOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import EnterasysEOSProfile


class Script(BaseGetVersion[EnterasysEOSProfile]):
    name = "Enterasys.EOS.get_version"
    cache = True

    rx_platform = re.compile(r"^Enterasys Networks, Inc. (?P<platform>\S+) Rev (?P<version>\S+)$")

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        v = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0], cached=True)
        match = self.ensure_search(self.rx_platform, v)
        r = {
            "vendor": "Enterasys",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {},
        }
        for oid, name in self.snmp.getnext(mib["ENTITY-MIB::entPhysicalSerialNum"]):
            if name:
                r["attributes"]["Serial Number"] = name
                break
        for oid, name in self.snmp.getnext(mib["ENTITY-MIB::entPhysicalHardwareRev"]):
            if name:
                r["attributes"]["HW version"] = name
                break
        for oid, name in self.snmp.getnext(mib["ENTITY-MIB::entPhysicalFirmwareRev"]):
            if name:
                r["attributes"]["Boot PROM"] = name
                break
        return cast("GetVersion", r)
