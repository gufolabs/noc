# ---------------------------------------------------------------------
# MikroTik.SwOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import MikroTikSwOSProfile


class Script(BaseGetChassisID[MikroTikSwOSProfile]):
    name = "MikroTik.SwOS.get_chassis_id"
    cache = True

    def execute(self):
        sys_info = self.profile.parseBrokenJson(self.http.get("/sys.b", cached=True, eof_mark=b"}"))
        return {"first_chassis_mac": sys_info["mac"], "last_chassis_mac": sys_info["mac"]}
