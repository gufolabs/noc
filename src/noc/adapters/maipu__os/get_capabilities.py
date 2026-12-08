# ---------------------------------------------------------------------
# Maipu.OS.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import MaipuOSProfile


class Script(BaseGetCapabilities[MaipuOSProfile]):
    name = "Maipu.OS.get_capabilities"
    rx_lldp_enabled = re.compile(r"\s+Global status of LLDP\s+:\s+Enable")

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        r = self.cli("show lldp")
        m = self.rx_lldp_enabled.match(r)
        return bool(m)
