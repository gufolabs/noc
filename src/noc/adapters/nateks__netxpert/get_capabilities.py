# ---------------------------------------------------------------------
# Nateks.NetXpert.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import NateksNetXpertProfile


class Script(BaseGetCapabilities[NateksNetXpertProfile]):
    name = "Nateks.NetXpert.get_capabilities"

    rx_lacp_id = re.compile(r"^\s+(?P<id>\d+)\s+\d+", re.MULTILINE)

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has STP enabled
        """
        cmd = self.cli("sh configuration", cached=True)
        return "spanning-tree" in cmd

    def has_lldp_cli(self):
        """
        Check box has LLDP enabled
        """
        cmd = self.cli("show configuration\r\n")
        return "lldp run" in cmd
