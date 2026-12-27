# ---------------------------------------------------------------------
# Qtech.QSW2500.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.text import ensure_search

from .profile import QtechQSW2500Profile


class Script(BaseGetChassisID[QtechQSW2500Profile]):
    name = "Qtech.QSW2500.get_chassis_id"
    cache = True

    def execute_cli(self, **kwargs: Any):
        ver = self.cli("show version", cached=True)
        match = ensure_search(self.profile.rx_ver, ver)
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
