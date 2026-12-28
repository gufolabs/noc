# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.remove_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.remove_vlan import BaseRemoveVlan

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseRemoveVlan[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.remove_vlan"

    def execute(self, vlan_id, **kwargs: Any) -> bool:
        if not self.scripts.has_vlan(vlan_id=vlan_id):
            return False
        with self.configure():
            self.cli(f"no vlan {int(vlan_id)}")
        self.save_config()
        return True
