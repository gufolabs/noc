# ---------------------------------------------------------------------
# DLink.DxS.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import DLinkDxSProfile


class Script(BaseAddVlan[DLinkDxSProfile]):
    name = "DLink.DxS.add_vlan"

    def execute(self, vlan_id, name, tagged_ports) -> bool:
        with self.configure():
            self.cli(f"create vlan {name} tag {int(vlan_id)}")
            if tagged_ports:
                for port in tagged_ports:
                    self.cli(f"config vlan {name} add tagged {port}")
        self.save_config()
        return True
