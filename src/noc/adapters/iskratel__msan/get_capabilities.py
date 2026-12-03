# ---------------------------------------------------------------------
# Iskratel.MSAN.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.igetcapabilities import BaseGetCapabilities
from noc.core.mib import mib

from .profile import IskratelMSANProfile


class Script(BaseGetCapabilities[IskratelMSANProfile]):
    name = "Iskratel.MSAN.get_capabilities"

    SNMP_GET_CHECK_OID = mib["SNMPv2-MIB::sysDescr", 0]

    CHECK_SNMP_GETNEXT = {
        "SNMP | MIB | VDSL2-LINE-MIB": mib["VDSL2-LINE-MIB::xdsl2LineBandStatusLnAtten"]
    }

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        cmd = self.cli("show lldp")
        return "disabled on all interfaces" not in cmd
