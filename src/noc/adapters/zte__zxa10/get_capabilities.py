# ---------------------------------------------------------------------
# ZTE.ZXA10.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import ZTEZXA10Profile


class Script(BaseGetCapabilities[ZTEZXA10Profile]):
    name = "ZTE.ZXA10.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has LLDP enabled
        """
        cmd = self.cli("show lldp config")
        return "enabledRxTx" in cmd
