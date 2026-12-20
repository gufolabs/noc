# ---------------------------------------------------------------------
# HP.ProCurve.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error, false_on_snmp_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities
from noc.core.mib import mib
from noc.core.validators import is_int

from .profile import HPProCurveProfile


class Script(BaseGetCapabilities[HPProCurveProfile]):
    name = "HP.ProCurve.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        r = self.cli("show lldp config")
        return "LLDP Enabled [Yes] : Yes" in r

    @false_on_snmp_error
    def has_lldp_snmp(self):
        """
        Check box has lldp enabled
        """
        r = self.snmp.get(mib["LLDP-MIB::lldpLocChassisIdSubtype", 0])
        return is_int(r) and r >= 1

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has stp enabled
        """
        r = self.cli("show spanning-tree")
        return "STP Enabled   : Yes" in r

    @false_on_cli_error
    def has_lacp_cli(self):
        """
        Check box has lacp enabled
        """
        r = self.cli("show lacp")
        return "Yes" in r

    @false_on_cli_error
    def has_display_cli(self) -> bool:
        self.cli("display interface brief", cached=True)
        return True

    def execute_platform_cli(self, caps) -> None:
        if not self.has_display_cli():
            caps["HP | ProCurve | CLI | Old"] = True
