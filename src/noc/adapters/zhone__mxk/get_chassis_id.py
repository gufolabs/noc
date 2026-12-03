# ---------------------------------------------------------------------
# Zhone.MXK.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetchassisid import BaseGetChassisID

from .profile import ZhoneMXKProfile


class Script(BaseGetChassisID[ZhoneMXKProfile]):
    name = "Zhone.MXK.get_chassis_id"
    cache = True

    def execute_cli(self):
        return []
