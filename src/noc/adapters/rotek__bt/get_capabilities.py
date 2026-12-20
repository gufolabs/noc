# ---------------------------------------------------------------------
# Rotek.BT.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import RotekBTProfile


class Script(BaseGetCapabilities[RotekBTProfile]):
    name = "Rotek.BT.get_capabilities"
    cache = True

    def execute_platform_snmp(self, caps) -> None:
        caps["Sensor | Controller"] = True
