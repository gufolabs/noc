# ----------------------------------------------------------------------
# Cisco.SMB.add_vlan
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

#  NOC module
# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import CiscoSMBProfile


class Script(BaseAddVlan[CiscoSMBProfile]):
    name = "Cisco.SMB.add_vlan"

    def execute_cli(self, vlan_id=None, name=None, tagged_ports=None, **kwargs: Any) -> bool:
        assert vlan_id is not None
        with self.configure():
            self.cli(f"interface vlan {int(vlan_id)}")
            self.cli(f"name {name}")
            self.cli("exit")
        self.save_config()
        return True
