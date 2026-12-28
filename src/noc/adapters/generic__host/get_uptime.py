# ---------------------------------------------------------------------
# Generic.Host.get_uptime
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_uptime import BaseGetUptime
from noc.core.mib import mib
from noc.core.snmp.error import SNMPError
from noc.core.validators import is_float

from .profile import GenericHostProfile


class Script(BaseGetUptime[GenericHostProfile]):
    """
    Returns system uptime in seconds
    """

    name = "Generic.Host.get_uptime"
    requires = []

    UPTIME_MULTIPLIER: float = 100.0

    def execute(self, **kwargs: Any) -> float | None:
        if self.has_snmp():
            with suppress(TimeoutError, SNMPError):
                su = self.snmp.get(mib["SNMPv2-MIB::sysUpTime", 0])
                # DES-1210-28/ME/B3 fw 10.04.B020 return 'VLAN-1002'
                if is_float(su):
                    return float(su) / self.UPTIME_MULTIPLIER
        return None
