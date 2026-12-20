# ---------------------------------------------------------------------
# Orion.NOS.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import OrionNOSProfile


class Script(BaseGetCapabilities[OrionNOSProfile]):
    name = "Orion.NOS.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has LLDP enabled
        """
        cmd = self.cli("show lldp statistic")
        return "LLDP is not enabled." not in cmd

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has STP enabled
        """
        cmd = self.cli("show spanning-tree")
        return "Disable" not in cmd

    @false_on_cli_error
    def has_oam_cli(self) -> bool:
        """
        Check box has Ethernet OAM enabled
        """
        # cmd = self.cli("show extended-oam status")
        # Need more examples
        return False
