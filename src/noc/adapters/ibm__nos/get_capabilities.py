# ---------------------------------------------------------------------
# IBM.NOS.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import IBMNOSProfile


class Script(BaseGetCapabilities[IBMNOSProfile]):
    name = "IBM.NOS.get_capabilities"

    rx_lldp = re.compile(r"LLDP setting\:\s+(?P<lldp>\w+)\s+", re.MULTILINE)

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        r = self.cli("show lldp | include setting")
        match = self.ensure_search(self.rx_lldp, r)
        return match.group("lldp") == "On"

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has stp enabled
        """
        r = self.cli("show spanning-tree")
        return "Spanning Tree is shut down" not in r
