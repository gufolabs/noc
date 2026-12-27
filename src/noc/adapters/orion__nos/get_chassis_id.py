# ---------------------------------------------------------------------
# Orion.NOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import OrionNOSProfile


class Script(BaseGetChassisID[OrionNOSProfile]):
    name = "Orion.NOS.get_chassis_id"
    cache = True

    def execute_cli(self, **kwargs: Any):
        v = self.profile.get_version(self)
        r = [{"first_chassis_mac": v["mac"], "last_chassis_mac": v["mac"]}]
        if v.get("mac2") is not None:
            r.append({"first_chassis_mac": v["mac2"], "last_chassis_mac": v["mac2"]})
        return r
