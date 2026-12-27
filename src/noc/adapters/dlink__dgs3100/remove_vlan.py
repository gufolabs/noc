# ---------------------------------------------------------------------
# DLink.DGS3100.remove_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.remove_vlan import BaseRemoveVlan

from .profile import DLinkDGS3100Profile


class Script(BaseRemoveVlan[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.remove_vlan"

    def execute(self, vlan_id, **kwargs: Any) -> bool:
        for v in self.scripts.get_vlans():
            if v["vlan_id"] == vlan_id:
                with self.configure():
                    self.cli(f"delete vlan {v['name']}")
                self.save_config()
                return True
        return False
