# ---------------------------------------------------------------------
# Linksys.SPS2xx.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import LinksysSPS2xxProfile


class Script(BaseGetCapabilities[LinksysSPS2xxProfile]):
    name = "Linksys.SPS2xx.get_capabilities"

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has STP enabled
        """
        cmd = self.cli("show spanning-tree active")
        return "  enabled  " in cmd
