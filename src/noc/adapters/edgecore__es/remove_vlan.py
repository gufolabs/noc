# ---------------------------------------------------------------------
# EdgeCore.ES.remove_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.remove_vlan import BaseRemoveVlan

from .profile import EdgeCoreESProfile


class Script(BaseRemoveVlan[EdgeCoreESProfile]):
    name = "EdgeCore.ES.remove_vlan"

    def execute(self, vlan_id, tagged_ports=None, **kwargs: Any) -> bool:
        if not self.scripts.has_vlan(vlan_id=vlan_id):
            return False
        with self.configure():
            self.cli("vlan database")
            self.cli(f"no vlan {int(vlan_id)}")
            self.cli("end")
            if tagged_ports:
                for port in tagged_ports:
                    self.cli(f"interface eth {int(port)}")
                    self.cli(f"switchport allowed vlan remove {int(vlan_id)}")
                    self.cli("end")
        return True
