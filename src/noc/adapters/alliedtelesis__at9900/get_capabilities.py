# ---------------------------------------------------------------------
# AlliedTelesis.AT9900.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities
from noc.core.mib import mib

from .profile import AlliedTelesisAT9900Profile


class Script(BaseGetCapabilities[AlliedTelesisAT9900Profile]):
    name = "AlliedTelesis.AT9900.get_capabilities"

    def has_lldp_snmp(self) -> bool:
        """
        Check box has lldp enabled
        """
        for v, r in self.snmp.getnext(mib["LLDP-MIB::lldpPortConfigAdminStatus"], bulk=False):
            if r != 4:
                return True
        return False

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        cmd = self.cli("show config dynamic", ignore_errors=True)
        return "enable lldp" in cmd
