# ---------------------------------------------------------------------
# ElectronR.KO01M.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import ElectronRKO01MProfile


class Script(BaseGetCapabilities[ElectronRKO01MProfile]):
    name = "ElectronR.KO01M.get_capabilities"

    oid = "1.3.6.1.2.1.1.1"

    def check_snmp_getnext(
        self, oid, bulk: bool = False, only_first: bool = True, version=None
    ) -> bool:
        """
        Check SNMP response to GETNEXT/BULK
        """
        return False

    def execute_platform_snmp(self, caps) -> None:
        caps["Sensor | Controller"] = True
