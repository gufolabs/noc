# ---------------------------------------------------------------------
# Alstec.7200.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import Alstec7200Profile


class Script(BaseGetCapabilities[Alstec7200Profile]):
    name = "Alstec.7200.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        r = self.cli("show lldp")
        return "LLDP transmit/receive disabled on all interfaces." not in r
