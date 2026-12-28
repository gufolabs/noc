# ---------------------------------------------------------------------
# Eltex.LTE.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import EltexLTEProfile


class Script(BaseAddVlan[EltexLTEProfile]):
    name = "Eltex.LTE.add_vlan"

    def execute(self, vlan_id, name, tagged_ports=None, **kwargs: Any) -> bool:
        with self.profile.switch(self):
            self.cli("configure")
            self.cli(f"vlan {int(vlan_id)}")
            if name:
                self.cli(f"name {name}")
            if tagged_ports:
                for port in tagged_ports:
                    self.cli(f"tagged {port}")
            self.cli("exit")
            self.cli("exit")
        self.save_config()
        return True
