# ---------------------------------------------------------------------
# HP.ProCurve9xxx.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import HPProCurve9xxxProfile


class Script(BaseAddVlan[HPProCurve9xxxProfile]):
    name = "HP.ProCurve9xxx.add_vlan"

    def execute(self, vlan_id, name, tagged_ports=None, **kwargs: Any) -> bool:
        with self.configure():
            self.cli(f"vlan {int(vlan_id)} name {name}")
            if tagged_ports:
                self.cli("tagged " + " ".join(tagged_ports))
            self.cli("exit")
        self.save_config()
        return True
