# ---------------------------------------------------------------------
# HP.GbE2.remove_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.remove_vlan import BaseRemoveVlan

from .profile import HPGbE2Profile


class Script(BaseRemoveVlan[HPGbE2Profile]):
    name = "HP.GbE2.remove_vlan"

    def execute(self, vlan_id, **kwargs: Any) -> bool:
        if not self.scripts.has_vlan(vlan_id=vlan_id):
            return False
        with self.configure():
            self.cli(f"/c/l2/vlan {int(vlan_id)}/del\ny\n")
        self.save_config()
        return True
