# ---------------------------------------------------------------------
# Huawei.VRP.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.iaddvlan import BaseAddVlan

from .profile import HuaweiVRPProfile


class Script(BaseAddVlan[HuaweiVRPProfile]):
    name = "Huawei.VRP.add_vlan"

    def execute(self, vlan_id, name, tagged_ports) -> bool:
        with self.configure():
            self.cli(f"vlan {int(vlan_id)}")
            self.cli(f"description {name}")
            self.cli("quit")
        self.save_config()
        return True
