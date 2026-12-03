# ---------------------------------------------------------------------
# EdgeCore.ES.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import EdgeCoreESProfile


class Script(BaseGetCapabilities[EdgeCoreESProfile]):
    name = "EdgeCore.ES.get_capabilities"

    rx_stp = re.compile(r"enabled/disabled\s*:\s*enabled")

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has STP enabled
        """
        # Spanning Tree Enabled/Disabled : Enabled
        try:
            r = self.cli("show spanning-tree brief | include Enabled/Disabled")
            r = r.strip()
            return ":" in r and r.rsplit(":", 1)[-1].strip().lower() == "enabled"
        except self.CLISyntaxError:
            try:
                r = self.cli("show spanning-tree brief")
                return "Enabled/Disabled : Enabled" in r
            except self.CLISyntaxError:
                r = self.cli("show spanning-tree")
                return bool(self.rx_stp.search(r))

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        try:
            r = self.cli("show lldp config | include LLDP Enable")
        except self.CLISyntaxError:
            r = self.cli("show lldp config")
        return "Yes" in r
