# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx

from .profile import MikroTikRouterOSProfile


class Script(BaseGetInterfaceStatusEx[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_interface_status_ex"
    HIGH_SPEED = 0

    def is_high_speed(self, data, speed):
        """
        Detect should we check ifHighSpeed
        Args:
            data: dict with
        """
        return data.get("oper_status") and speed == self.HIGH_SPEED
