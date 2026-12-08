# ----------------------------------------------------------------------
# Vertiv.PDU.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import VertivPDUProfile


class Script(BaseGetVersion[VertivPDUProfile]):
    name = "Vertiv.PDU.get_version"
    cache = True

    def execute_snmp(self, **kwargs) -> GetVersion:
        # productPlatform - .1.3.6.1.4.1.21239.5.2.1.11.0
        platform = self.snmp.get("1.3.6.1.4.1.21239.5.2.1.1.0")
        firmware = self.snmp.get("1.3.6.1.4.1.21239.5.2.1.2.0")
        if not platform:
            # Use SysName for old version
            platform = self.snmp.get(mib["SNMPv2-MIB::sysName", 0])
        if not platform:
            raise self.NotSupportedError
        return {"vendor": "Vertiv", "platform": platform, "version": firmware}
