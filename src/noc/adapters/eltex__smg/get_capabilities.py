# ---------------------------------------------------------------------
# Eltex.SMG.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import Script as GetCapabilitiesScript


class Script(GetCapabilitiesScript):
    name = "Eltex.SMG.get_capabilities"
    cache = True

    def execute_platform_snmp(self, caps) -> None:
        caps["Network | SMG"] = True
