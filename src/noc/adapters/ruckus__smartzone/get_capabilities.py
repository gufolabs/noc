# ---------------------------------------------------------------------
# Ruckus.SmartZone.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import RuckusSmartZoneProfile


class Script(BaseGetCapabilities[RuckusSmartZoneProfile]):
    name = "Ruckus.SmartZone.get_capabilities"
    cache = True

    def execute_platform_snmp(self, caps) -> None:
        if self.is_platform_smartzone:
            caps["CPE | Controller"] = True

    def execute_platform_cli(self, caps) -> None:
        if self.is_platform_smartzone:
            caps["CPE | Controller"] = True
