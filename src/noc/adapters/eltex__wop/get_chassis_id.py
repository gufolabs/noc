# ---------------------------------------------------------------------
# Eltex.WOP.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import EltexWOPProfile


class Script(BaseGetChassisID[EltexWOPProfile]):
    name = "Eltex.WOP.get_chassis_id"

    def execute_cli(self, **kwargs):
        d = self.cli("get system", cached=True)
        for line in d.splitlines():
            r = line.split(" ", 1)
            if r[0] == "base-mac":
                mac = r[1].strip()
        return [{"first_chassis_mac": mac, "last_chassis_mac": mac}]
