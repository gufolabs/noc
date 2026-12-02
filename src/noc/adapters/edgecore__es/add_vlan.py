# ---------------------------------------------------------------------
# EdgeCore.ES.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.iaddvlan import BaseAddVlan

from .profile import EdgeCoreESProfile


class Script(BaseAddVlan[EdgeCoreESProfile]):
    name = "EdgeCore.ES.add_vlan"

    def execute(self, vlan_id, name, tagged_ports) -> bool:
        with self.configure():
            self.cli("vlan database")
            self.cli(f"vlan {int(vlan_id)} name {name} m e s a")
            self.cli("end")
            if tagged_ports:
                for port in tagged_ports:
                    self.cli(f"interface eth {port}")
                    self.cli(f"switchport allowed vlan add {vlan_id} tagged")
                    self.cli("end")
        return True
