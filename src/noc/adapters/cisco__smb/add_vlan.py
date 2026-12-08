# ----------------------------------------------------------------------
# Cisco.SMB.add_vlan
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

#  NOC module
# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import CiscoSMBProfile


class Script(BaseAddVlan[CiscoSMBProfile]):
    name = "Cisco.SMB.add_vlan"

    def execute_cli(self, vlan_id, name, tagged_ports) -> bool:
        with self.configure():
            self.cli(f"interface vlan {int(vlan_id)}")
            self.cli(f"name {name}")
            self.cli("exit")
        self.save_config()
        return True
