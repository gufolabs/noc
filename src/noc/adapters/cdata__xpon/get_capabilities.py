# ----------------------------------------------------------------------
# CData.xPON.get_capabilities
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import CDataxPONProfile


class Script(BaseGetCapabilities[CDataxPONProfile]):
    name = "CData.xPON.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has LLDP enabled
        """
        with self.configure():
            cmd = self.cli("show lldp configuration")
        return "Enable" in cmd
