# ---------------------------------------------------------------------
# Huawei.VRP3.add_vlan
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import HuaweiVRP3Profile


class Script(BaseAddVlan[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.add_vlan"

    def execute(self, vlan_id, name, tagged_ports=None, **kwargs: Any) -> bool:
        with self.configure():
            self.cli("interface lan 0/0 \n")
            self.cli(f"vlan {int(vlan_id)} common\n")
            self.cli("exit\n")
            if tagged_ports:
                for port in tagged_ports:
                    self.cli(
                        f"pvc  adsl {port} 0 35 lan 0/0 {int(vlan_id)} 1 disable 1483b off off 1 1"
                    )
        self.save_config()
        return True
