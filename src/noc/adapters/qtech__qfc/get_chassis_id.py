# ---------------------------------------------------------------------
# Qtech.QFC.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import QtechQFCProfile


class Script(BaseGetChassisID[QtechQFCProfile]):
    name = "Qtech.QFC.get_chassis_id"
    cache = True

    def execute_snmp(self, **kwargs: Any):
        if self.is_lite:
            base = self.snmp.get("1.3.6.1.4.1.27514.103.0.4.0")
        else:
            base = self.snmp.get("1.3.6.1.4.1.27514.102.0.4.0")
        if base:
            return [{"first_chassis_mac": base, "last_chassis_mac": base}]
