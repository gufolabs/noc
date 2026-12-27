# ---------------------------------------------------------------------
# Brocade.IronWare.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import BrocadeIronWareProfile


class Script(BaseAddVlan[BrocadeIronWareProfile]):
    name = "Brocade.IronWare.add_vlan"

    def execute_cli(self, vlan_id=None, name=None, tagged_ports=None, **kwargs: Any) -> bool:
        assert vlan_id is not None
        with self.configure():
            self.cli(f"vlan {int(vlan_id)} name {name}")
            if tagged_ports:
                self.cli("tagged " + " ".join(tagged_ports))
            self.cli("exit")
        self.save_config()
        return True
