# ---------------------------------------------------------------------
# Cisco.IOSXR.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import CiscoIOSXRProfile


class Script(BaseGetCapabilities[CiscoIOSXRProfile]):
    name = "Cisco.IOSXR.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        r = self.cli("show lldp neighbors")
        return "% LLDP is not enabled" not in r

    @false_on_cli_error
    def has_lacp_cli(self):
        """
        Check LACP Status
        """
        return self.cli("show lacp counters")

    @false_on_cli_error
    def has_cdp_cli(self):
        """
        Check box has cdp enabled
        """
        r = self.cli("show cdp neighbors")
        return "% CDP is not enabled" not in r

    @false_on_cli_error
    def has_oam_cli(self):
        """
        Check box has oam enabled
        """
        r = self.cli("show ethernet oam summary")
        return (
            "There are no interfaces with Ethernet Link OAM configured" not in r
        )  # @todo:  not tested
