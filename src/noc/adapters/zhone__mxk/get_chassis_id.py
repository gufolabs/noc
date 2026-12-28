# ---------------------------------------------------------------------
# Zhone.MXK.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID, GetChassisID

from .profile import ZhoneMXKProfile


class Script(BaseGetChassisID[ZhoneMXKProfile]):
    name = "Zhone.MXK.get_chassis_id"
    cache = True

    def execute_cli(self, **kwargs: Any) -> list[GetChassisID]:
        return []
