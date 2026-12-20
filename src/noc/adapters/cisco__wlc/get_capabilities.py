# ---------------------------------------------------------------------
# Cisco.WLC.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error, false_on_snmp_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities
from noc.core.mib import mib

from .profile import CiscoWLCProfile


class Script(BaseGetCapabilities[CiscoWLCProfile]):
    name = "Cisco.WLC.get_capabilities"

    @false_on_snmp_error
    def has_cdp_snmp(self):
        """
        Check box has cdp enabled
        """
        r = self.snmp.get(mib["CISCO-CDP-MIB::cdpGlobalRun", 0])
        return r == 1

    @false_on_cli_error
    def has_cdp_cli(self):
        """
        Check box has cdp enabled
        """
        r = self.cli("show cdp neighbors")
        return "% CDP is not enabled" not in r

    def execute_platform_snmp(self, caps) -> None:
        if self.is_air_ct:
            caps["CPE | Controller"] = True

    def execute_platform_cli(self, caps) -> None:
        if self.is_air_ct5:
            caps["CPE | Controller"] = True
