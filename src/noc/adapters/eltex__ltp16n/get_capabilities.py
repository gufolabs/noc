# ---------------------------------------------------------------------
# Eltex.LTP16N.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_snmp_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities
from noc.core.mib import mib

from .profile import EltexLTP16NProfile


class Script(BaseGetCapabilities[EltexLTP16NProfile]):
    name = "Eltex.LTP16N.get_capabilities"
    cache = True

    def get_cpe_num(self):
        return len(self.scripts.get_cpe())

    def execute_platform_cli(self, caps) -> None:
        cpe_num = self.get_cpe_num()
        if cpe_num:
            caps["DB | CPEs"] = cpe_num
            caps["Network | PON | OLT"] = True

    def execute_platform_snmp(self, caps) -> None:
        cpe_num = self.get_cpe_num()
        if cpe_num:
            caps["DB | CPEs"] = cpe_num
            caps["Network | PON | OLT"] = True

    @false_on_snmp_error
    def has_lldp_snmp(self):
        """
        Check box has lldp enabled on Eltex
        """
        r = self.snmp.get(mib["LLDP-MIB::lldpStatsRemTablesInserts", 0])
        if r:
            return True
