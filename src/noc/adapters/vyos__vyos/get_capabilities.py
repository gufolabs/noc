# ---------------------------------------------------------------------
# VyOS.VyOS.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import VyOSVyOSProfile


class Script(BaseGetCapabilities[VyOSVyOSProfile]):
    name = "VyOS.VyOS.get_capabilities"

    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        r = self.cli("show lldp neighbors")
        return "LLDP not configured" not in r
