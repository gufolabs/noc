# ---------------------------------------------------------------------
# Force10.FTOS.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.iaddvlan import BaseAddVlan

from .profile import Force10FTOSProfile


class Script(BaseAddVlan[Force10FTOSProfile]):
    name = "Force10.FTOS.add_vlan"

    def execute(self, vlan_id, name, tagged_ports) -> bool:
        with self.configure():
            self.cli(f"interface vlan {int(vlan_id)}")
            self.cli(f"name {name}")
            for tp in tagged_ports:
                self.cli(f"tagged {tp}")
            self.cli("no shutdown")
            self.cli("exit")
        self.save_config()
        return True
