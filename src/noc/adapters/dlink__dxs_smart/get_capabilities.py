# ---------------------------------------------------------------------
# DLink.DxS_Smart.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import DLinkDxSSmartProfile


class Script(BaseGetCapabilities[DLinkDxSSmartProfile]):
    name = "DLink.DxS_Smart.get_capabilities"

    def has_lldp_snmp(self):
        """
        Check box has lldp enabled
        """
        # swL2DevCtrlLLDPState can only get from l2mgmt-mib
        # LLDP-MIB::lldpStatsRemTablesInserts.0
        try:
            r = self.snmp.get("1.0.8802.1.1.2.1.2.2.0")
            if r:
                return True
        except self.snmp.TimeOutError:
            return False
