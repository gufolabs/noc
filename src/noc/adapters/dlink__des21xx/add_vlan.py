# ---------------------------------------------------------------------
# DLink.DES21xx.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import DLinkDES21xxProfile


class Script(BaseAddVlan[DLinkDES21xxProfile]):
    name = "DLink.DES21xx.add_vlan"

    def execute(self, vlan_id, name, tagged_ports=None, **kwargs: Any) -> bool:
        v = self.scripts.get_version()
        cmd = f"create vlan tag {int(vlan_id)}"
        if v["version"][0] >= "5":  # sofrware version 5.0.0 or above
            cmd += f" desc {name}"
        with self.configure():
            self.cli(cmd)
            if tagged_ports:
                for port in tagged_ports:
                    if v["version"][0] >= "5":
                        cmd = f"config vlan vid {int(vlan_id)} add tagged {port}"
                    else:
                        cmd = f"config vlan tag {int(vlan_id)} add tagged {port}"
                    self.cli(cmd)
        self.save_config()
        return True
