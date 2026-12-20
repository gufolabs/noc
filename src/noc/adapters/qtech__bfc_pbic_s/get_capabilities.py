# ---------------------------------------------------------------------
# Qtech.BFC_PBIC_S.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import QtechBFCPBICSProfile


class Script(BaseGetCapabilities[QtechBFCPBICSProfile]):
    name = "Qtech.BFC_PBIC_S.get_capabilities"

    def execute_platform_snmp(self, caps) -> None:
        caps["Sensor | Controller"] = True
