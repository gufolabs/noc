# ---------------------------------------------------------------------
# Zyxel.ZyNOS.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.iaddvlan import BaseAddVlan

from .profile import ZyxelZyNOSProfile


class Script(BaseAddVlan[ZyxelZyNOSProfile]):
    name = "Zyxel.ZyNOS.add_vlan"

    def execute(self, vlan_id, name, tagged_ports) -> bool:
        with self.configure():
            self.cli(f"vlan {int(vlan_id)}")
            self.cli(f"name {name}")
            if tagged_ports:
                for port in tagged_ports:
                    self.cli(f"fixed {port}")
            self.cli("exit")
        self.save_config()
        return True
