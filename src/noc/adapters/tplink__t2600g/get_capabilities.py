# ---------------------------------------------------------------------
# TPLink.T2600G.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_snmp_error
from noc.core.adapters.igetcapabilities import BaseGetCapabilities
from noc.core.mib import mib
from noc.core.validators import is_int

from .profile import TPLinkT2600GProfile


class Script(BaseGetCapabilities[TPLinkT2600GProfile]):
    name = "TPLink.T2600G.get_capabilities"

    @false_on_snmp_error
    def has_lldp_snmp(self):
        """
        Check box has lldp enabled
        """
        r = self.snmp.get(mib["LLDP-MIB::lldpLocChassisIdSubtype", 0])
        return is_int(r) and r >= 1
