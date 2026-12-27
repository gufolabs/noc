# ---------------------------------------------------------------------
# Force10.FTOS.remove_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.remove_vlan import BaseRemoveVlan

from .profile import Force10FTOSProfile


class Script(BaseRemoveVlan[Force10FTOSProfile]):
    name = "Force10.FTOS.remove_vlan"

    def execute(self, vlan_id, **kwargs: Any) -> bool:
        if not self.scripts.has_vlan(vlan_id=vlan_id):
            return False
        with self.configure():
            self.cli(f"no interface vlan {int(vlan_id)}")
        self.save_config()
        return True
