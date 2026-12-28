# ---------------------------------------------------------------------
# DLink.DES21xx.remove_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.remove_vlan import BaseRemoveVlan

from .profile import DLinkDES21xxProfile


class Script(BaseRemoveVlan[DLinkDES21xxProfile]):
    name = "DLink.DES21xx.remove_vlan"

    def execute(self, vlan_id, **kwargs: Any) -> bool:
        self.cli(f"delete vlan tag {int(vlan_id)}")
        self.save_config()
        return True
