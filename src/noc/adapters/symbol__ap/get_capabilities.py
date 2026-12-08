# ---------------------------------------------------------------------
# Symbol.AP.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import SymbolAPProfile


class Script(BaseGetCapabilities[SymbolAPProfile]):
    name = "Symbol.AP.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has LLDP enabled
        """
        c = self.cli("show lldp neighbors", cached=True)
        return "------------" in c
