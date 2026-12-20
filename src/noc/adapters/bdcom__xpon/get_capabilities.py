# ---------------------------------------------------------------------
# BDCOM.xPON.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import BDCOMxPONProfile


class Script(BaseGetCapabilities[BDCOMxPONProfile]):
    name = "BDCOM.xPON.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        #  Check box has lldp enabled
        r = self.cli("show lldp neighbors")
        return "LLDP is not enabled" not in r

    @false_on_cli_error
    def has_stp_cli(self):
        #  Check box has stp enabled
        r = self.cli("show spanning-tree")
        return not (
            "No spanning tree instance exists." in r or "No spanning tree instances exists." in r
        )

    def execute_platform_cli(self, caps) -> None:
        caps["Network | PON | OLT"] = True

    def execute_platform_snmp(self, caps) -> None:
        caps["Network | PON | OLT"] = True
