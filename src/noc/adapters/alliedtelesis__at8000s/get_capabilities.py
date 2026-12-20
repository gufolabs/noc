# ---------------------------------------------------------------------
# AlliedTelesis.AT8000S.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities
from noc.core.text import parse_table

from .profile import AlliedTelesisAT8000SProfile


class Script(BaseGetCapabilities[AlliedTelesisAT8000SProfile]):
    name = "AlliedTelesis.AT8000S.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has LLDP enabled
        """
        cmd = self.cli("show lldp configuration")
        return "LLDP state: Enabled" in cmd

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has STP enabled
        """
        cmd = self.cli("show spanning-tree active")
        return "  enabled  " in cmd

    def execute_platform_cli(self, caps) -> None:
        with suppress(self.CLISyntaxError):
            s = []
            v = self.cli("show stack", cached=True)
            s.extend(i[0] for i in parse_table(v, footer="Topology is "))
            if s:
                caps["Stack | Members"] = len(s) if len(s) != 1 else 0
                caps["Stack | Member Ids"] = " | ".join(s)
