# ---------------------------------------------------------------------
# DLink.DxS.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx

from .profile import DLinkDxSProfile


class Script(BaseGetInterfaceStatusEx[DLinkDxSProfile]):
    name = "DLink.DxS.get_interface_status_ex"
    HIGH_SPEED = 0

    def is_high_speed(self, data, speed):
        """
        Detect should we check ifHighSpeed
        Args:
            data: dict with
        """
        # Avoiding crashes on service interfaces
        if "oper_status" not in data:
            return False
        # Some devices reporting 1410065408 instead 4294967295
        return speed in [1410065408, 4294967295] and data["oper_status"]
