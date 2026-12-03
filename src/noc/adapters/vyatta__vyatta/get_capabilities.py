# ---------------------------------------------------------------------
# Vyatta.Vyatta.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import VyattaVyattaProfile


class Script(BaseGetCapabilities[VyattaVyattaProfile]):
    name = "Vyatta.Vyatta.get_capabilities"

    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        r = self.cli("show lldp neighbors")
        return "LLDP not configured" not in r
