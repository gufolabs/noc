# ---------------------------------------------------------------------
# VMWare.vHost.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from ..vim import VIMScript
from .profile import VMWarevHostProfile


class Script(BaseGetCapabilities[VMWarevHostProfile], VIMScript):
    name = "VMWare.vHost.get_capabilities"

    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        assert self.controller is not None
        h = self.vim.get_host_by_id(self.controller.global_id)
        if not bool(h.config.capabilities.supportsNetworkHints):
            return False
        hints = h.configManager.networkSystem.QueryNetworkHint()
        return hints and hints[0].lldpInfo

    def has_cdp(self):
        """
        Check box has cdp enabled
        """
        assert self.controller is not None
        h = self.vim.get_host_by_id(self.controller.global_id)
        if not bool(h.config.capabilities.supportsNetworkHints):
            return False
        hints = h.configManager.networkSystem.QueryNetworkHint()
        return hints and hints[0].connectedSwitchPort
