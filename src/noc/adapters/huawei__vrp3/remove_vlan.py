# ---------------------------------------------------------------------
# Huawei.VRP3.remove_vlan
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.remove_vlan import BaseRemoveVlan

from .profile import HuaweiVRP3Profile


class Script(BaseRemoveVlan[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.remove_vlan"

    def execute(self, vlan_id, **kwargs: Any) -> bool:
        for v in self.scripts.get_vlans():
            if v["vlan_id"] == vlan_id:
                with self.configure():
                    self.cli("interface lan 0/0 \n")
                    self.cli(f"no vlan vlanId {int(v['vlan_id'])}")
                self.save_config()
                return True
        return False
