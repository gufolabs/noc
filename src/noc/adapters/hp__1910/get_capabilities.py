# ---------------------------------------------------------------------
# HP.ProCurve.get_capabilities.ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import HP1910Profile


class Script(BaseGetCapabilities[HP1910Profile]):
    name = "HP.1910.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        r = self.cli("display lldp status")
        return "Global status of LLDP: Enable" in r
