# ---------------------------------------------------------------------
# HP.GbE2.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import HPGbE2Profile


class Script(BaseAddVlan[HPGbE2Profile]):
    name = "HP.GbE2.add_vlan"

    def execute(self, vlan_id, name, tagged_ports=None, **kwargs: Any) -> bool:
        with self.configure():
            self.cli(f"/c/l2/vlan {int(vlan_id)}/ena")
            self.cli(f"/c/l2/vlan {int(vlan_id)}/name {name}")
            for tp in tagged_ports or ():
                self.cli(f"/c/l2/vlan {int(vlan_id)}/add {tp}")
        self.save_config()
        return True
