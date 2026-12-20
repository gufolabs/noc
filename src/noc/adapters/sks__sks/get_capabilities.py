# ---------------------------------------------------------------------
# SKS.SKS.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import SKSSKSProfile


class Script(BaseGetCapabilities[SKSSKSProfile]):
    name = "SKS.SKS.get_capabilities"

    rx_stack = re.compile(r"^\s+(?P<box_id>\d+)\s+\d+\S+\s+\d+\S+\s+ \d+\S+", re.MULTILINE)

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has LLDP enabled
        """
        try:
            cmd = self.cli("show lldp configuration", cached=True)
            return "LLDP state: Enabled" in cmd
        except self.CLISyntaxError:
            # On SKS-16E1-IP-I-4P Series Software, Version 2.2.0C Build 40897
            # we are not have way, to see, if lldp enabled global
            return True

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has STP enabled
        """
        try:
            cmd = self.cli("show spanning-tree active")
            return "  enabled  " in cmd
        except self.CLISyntaxError:
            cmd = self.cli("show spanning-tree")
            return "No spanning tree instance exists" not in cmd

    def execute_platform_cli(self, caps) -> None:
        with suppress(self.CLISyntaxError):
            cmd = self.cli("show version", cached=True)
            s = [match.group("box_id") for match in self.rx_stack.finditer(cmd)]
            if s:
                caps["Stack | Members"] = len(s) if len(s) != 1 else 0
                caps["Stack | Member Ids"] = " | ".join(s)
