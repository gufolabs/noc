# ----------------------------------------------------------------------
# Cisco.SMB.remove_vlan
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.remove_vlan import BaseRemoveVlan

from .profile import CiscoSMBProfile


class Script(BaseRemoveVlan[CiscoSMBProfile]):
    name = "Cisco.SMB.remove_vlan"

    def execute_cli(self, vlan_id=None, **kwargs: Any) -> bool:
        assert vlan_id is not None
        if not self.scripts.has_vlan(vlan_id=vlan_id):
            return False
        with self.configure():
            self.cli(f"no vlan {int(vlan_id)}")
        self.save_config()
        return True
