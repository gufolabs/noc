# Qtech.QOS.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error, false_on_snmp_error
from noc.core.adapters.igetcapabilities import BaseGetCapabilities
from noc.core.mib import mib

from .profile import QtechQOSProfile


class Script(BaseGetCapabilities[QtechQOSProfile]):
    name = "Qtech.QOS.get_capabilities"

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
        Check box has lldp enabled
        """
        try:
            r = self.snmp.get(mib["LLDP-MIB::lldpStatsRemTablesInserts", 0])
            if r:
                return True
        except self.snmp.TimeOutError:
            return False
