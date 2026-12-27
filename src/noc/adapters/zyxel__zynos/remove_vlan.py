# ---------------------------------------------------------------------
# Zyxel.ZyNOS.remove_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.remove_vlan import BaseRemoveVlan

from .profile import ZyxelZyNOSProfile


class Script(BaseRemoveVlan[ZyxelZyNOSProfile]):
    name = "Zyxel.ZyNOS.remove_vlan"

    def execute(self, vlan_id, **kwargs: Any) -> bool:
        for v in self.scripts.get_vlans():
            if v["vlan_id"] == vlan_id:
                with self.configure():
                    self.cli(f"no vlan {v['vlan_id']}")
                self.save_config()
                return True
        return False
