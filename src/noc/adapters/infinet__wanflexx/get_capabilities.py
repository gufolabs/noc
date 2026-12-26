# ---------------------------------------------------------------------
# InfiNet.WANFlexX.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import InfiNetWANFlexXProfile


class Script(BaseGetCapabilities[InfiNetWANFlexXProfile]):
    name = "InfiNet.WANFlexX.get_capabilities"

    rx_lldp = re.compile(r"LLDP Mode: (?P<mode>(?:TxRx|Tx only|Rx only|disabled))")

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has LLDP enabled
        """
        cmd = self.cli("lldp report")
        match = self.ensure_search(self.rx_lldp, cmd)
        return match.group("mode") != "disabled"
