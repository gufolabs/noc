# ---------------------------------------------------------------------
# Eltex.PON.remove_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.remove_vlan import BaseRemoveVlan

from .profile import EltexPONProfile


class Script(BaseRemoveVlan[EltexPONProfile]):
    name = "Eltex.PON.remove_vlan"

    def execute(self, vlan_id, **kwargs: Any) -> bool:
        if not self.scripts.has_vlan(vlan_id=vlan_id):
            return False
        with self.profile.switch(self):
            #            with self.configure():  # Fix BUG...
            self.cli("configure\r")  # Fix BUG...
            self.cli(f"no vlan {int(vlan_id)}\r")
            self.cli("exit\r")  # Fix BUG...
        self.save_config()
        return True
