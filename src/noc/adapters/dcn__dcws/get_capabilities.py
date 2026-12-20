# ---------------------------------------------------------------------
# DCN.DCWS.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import DCNDCWSProfile


class Script(BaseGetCapabilities[DCNDCWSProfile]):
    name = "DCN.DCWS.get_capabilities"
    cache = True

    def execute_platform_cli(self, caps) -> None:
        if self.is_platform_dcws:
            caps["CPE | Controller"] = True

    def execute_platform_snmp(self, caps) -> None:
        if self.is_platform_dcws:
            caps["CPE | Controller"] = True
