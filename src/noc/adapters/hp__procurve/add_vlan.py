# ---------------------------------------------------------------------
# HP.ProCurve.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.iaddvlan import BaseAddVlan

from .profile import HPProCurveProfile


class Script(BaseAddVlan[HPProCurveProfile]):
    name = "HP.ProCurve.add_vlan"

    def execute(self, vlan_id, name, tagged_ports) -> bool:
        with self.configure():
            self.cli(f"vlan {int(vlan_id)}")
            self.cli(f"name {name}")
            if tagged_ports:
                self.cli("tagged " + " ".join(tagged_ports))
            self.cli("exit")
        self.save_config()
        return True
