# ---------------------------------------------------------------------
# DCN.DCWL.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import DCNDCWLProfile


class Script(BaseGetChassisID[DCNDCWLProfile]):
    name = "DCN.DCWL.get_chassis_id"
    cache = True

    def execute(self, **kwargs: Any):
        r = []
        d = self.cli("get system detail", cached=True)
        for line in d.splitlines():
            r = line.split(" ", 1)
            if r[0] == "base-mac":
                mac = r[1].strip()
        return [{"first_chassis_mac": mac, "last_chassis_mac": mac}]
