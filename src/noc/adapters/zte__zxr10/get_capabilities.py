# ---------------------------------------------------------------------
# ZTE.ZXR10.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import ZTEZXR10Profile


class Script(BaseGetCapabilities[ZTEZXR10Profile]):
    name = "ZTE.ZXR10.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        cmd = self.cli("show lldp config")
        return "Lldp curneighbor: 0" not in cmd
