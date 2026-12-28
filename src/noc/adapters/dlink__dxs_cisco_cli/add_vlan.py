# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseAddVlan[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.add_vlan"

    def execute(self, vlan_id, name, tagged_ports=None, **kwargs: Any) -> bool:
        with self.configure():
            self.cli(f"vlan {int(vlan_id)}")
            self.cli(f"name {name}")
            self.cli("exit")
        self.save_config()
        return True
