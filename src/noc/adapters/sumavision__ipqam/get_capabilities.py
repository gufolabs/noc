# ---------------------------------------------------------------------
# Sumavision.IPQAM.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import SumavisionIPQAMProfile


class Script(BaseGetCapabilities[SumavisionIPQAMProfile]):
    name = "Sumavision.IPQAM.get_capabilities"

    def execute_platform_snmp(self, caps):
        caps["Network | DVBC"] = True
