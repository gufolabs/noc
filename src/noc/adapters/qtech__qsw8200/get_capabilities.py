# ---------------------------------------------------------------------
# Qtech.QSW8200.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error, false_on_snmp_error
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import QtechQSW8200Profile


class Script(BaseGetCapabilities[QtechQSW8200Profile]):
    name = "Qtech.QSW8200.get_capabilities"

    rx_lldp = re.compile(r"LLDP enable status:\s+enable")

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        cmd = self.cli("show lldp local config")
        return bool(self.rx_lldp.search(cmd))

    @false_on_snmp_error
    def has_lldp_snmp(self):
        """
        Check box has LLDP enabled
        """
        r = self.snmp.get("1.0.8802.1.1.2.1.2.2.0")
        if r:
            return True
