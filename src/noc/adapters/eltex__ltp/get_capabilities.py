# ---------------------------------------------------------------------
# Eltex.LTP.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import EltexLTPProfile


class Script(BaseGetCapabilities[EltexLTPProfile]):
    name = "Eltex.LTP.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled on Eltex
        """
        with self.profile.switch(self):
            cmd = self.cli("show lldp configuration", ignore_errors=True)
            return "State: Enabled" in cmd
