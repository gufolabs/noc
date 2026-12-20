# ---------------------------------------------------------------------
# Iskratel.ESCOM.get_capabilities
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
from noc.core.text import parse_table

from .profile import IskratelESCOMProfile


class Script(BaseGetCapabilities[IskratelESCOMProfile]):
    name = "Iskratel.ESCOM.get_capabilities"
    cache = True

    rx_stack = re.compile(r"^\s*(?P<box_id>\d+)\s+\S+\s*\n", re.MULTILINE)
    rx_lldp_out_traffic = re.compile(r"Total\sframes\sout\s*:\s*(?P<frames>\d+)")

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has LLDP enabled
        """
        if self.is_escom_l:
            cmd = self.cli("show lldp traffic")
            cmd = self.rx_lldp_out_traffic.search(cmd)
            if cmd and int(cmd.group("frames")) > 0:
                return True
        else:
            cmd = self.cli("show lldp configuration")
            return "LLDP state: Enabled" in cmd

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has STP enabled
        """
        if self.is_escom_l:
            cmd = self.cli("show spanning-tree")
            return "Spanning tree enabled" in cmd
        cmd = self.cli("show spanning-tree active")
        return "  enabled  " in cmd

    @false_on_cli_error
    def has_lacp_cli(self):
        """
        Check stack members
        """
        if not self.is_escom_l:
            return False
        r = self.cli("show aggregator-group summary", cached=True)
        r = parse_table(r)
        return bool(r)

    def execute_platform_cli(self, caps) -> None:
        with suppress(self.CLISyntaxError):
            cmd = self.cli("show system id", cached=True)
            s = [match.group("box_id") for match in self.rx_stack.finditer(cmd)]
            if s:
                caps["Stack | Members"] = len(s) if len(s) != 1 else 0
                caps["Stack | Member Ids"] = " | ".join(s)
