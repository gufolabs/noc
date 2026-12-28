# ---------------------------------------------------------------------
# Qtech.QFC.get_uptime
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_uptime import BaseGetUptime
from noc.core.snmp.error import SNMPError
from noc.core.validators import is_float

from .profile import QtechQFCProfile


class Script(BaseGetUptime[QtechQFCProfile]):
    """
    Returns system uptime in seconds
    """

    name = "Qtech.QFC.get_uptime"
    requires = []

    def check_oid(self) -> str:
        if self.is_lite:
            return "103.0.12.0"
        return "102.0.19.0"

    def execute(self, **kwargs: Any) -> float | None:
        if self.has_snmp():
            with suppress(TimeoutError, SNMPError):
                su = self.snmp.get(f"1.3.6.1.4.1.27514.{self.check_oid()}")
                # DES-1210-28/ME/B3 fw 10.04.B020 return 'VLAN-1002'
                if is_float(su):
                    return float(su) // 100.0
        return None
