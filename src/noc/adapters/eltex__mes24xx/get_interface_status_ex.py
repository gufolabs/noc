# ---------------------------------------------------------------------
# Eltex.MES24xx.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx

from .profile import EltexMES24xxProfile


class Script(BaseGetInterfaceStatusEx[EltexMES24xxProfile]):
    name = "Eltex.MES24xx.get_interface_status_ex"
    rx_te = re.compile(r"Te")

    def is_high_speed(self, data, speed) -> bool:
        """
        Detect should we check ifHighSpeed
        Args:
            data: dict with
        """

        return bool(self.rx_te.search(data["interface"]))
