# ---------------------------------------------------------------------
# AlliedTelesis.AT8100.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import AlliedTelesisAT8100Profile


class Script(BaseGetCapabilities[AlliedTelesisAT8100Profile]):
    name = "AlliedTelesis.AT8100.get_capabilities"
    cache = True

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has LLDP enabled
        """
        cmd = self.cli("show lldp")
        return ".. Enabled" in cmd

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has STP enabled
        """
        cmd = self.cli("show switch", cached=True)
        return "RSTP" in cmd
