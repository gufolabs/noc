# ----------------------------------------------------------------------
# 3Com.SuperStack3_4400.get_chassis_id
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import _3ComSuperStack34400Profile


class Script(BaseGetChassisID[_3ComSuperStack34400Profile]):
    name = "3Com.SuperStack3_4400.get_chassis_id"
    cache = True

    def execute(self, **kwargs: Any):
        v = self.profile.get_hardware(self)
        return {"first_chassis_mac": v["mac"], "last_chassis_mac": v["mac"]}
