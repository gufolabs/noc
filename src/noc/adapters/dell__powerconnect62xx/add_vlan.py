# ---------------------------------------------------------------------
# Dell.Powerconnect62xx.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import DellPowerconnect62xxProfile


class Script(BaseAddVlan[DellPowerconnect62xxProfile]):
    name = "Dell.Powerconnect62xx.add_vlan"

    def execute(self, vlan_id, name, tagged_ports=None, **kwargs: Any) -> bool:
        with self.configure():
            self.cli("vlan database")
            self.cli(f"vlan {int(vlan_id)}")
            self.cli("exit")
            self.cli(f"interface vlan {int(vlan_id)}")
            self.cli(f'name "{name}"')
        self.save_config()
        return True
