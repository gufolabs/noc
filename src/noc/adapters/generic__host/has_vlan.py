# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.has_vlan import BaseHasVlan

from .profile import GenericHostProfile


class Script(BaseHasVlan[GenericHostProfile]):
    name = "Generic.Host.has_vlan"
    requires = ["get_vlans"]

    def execute(self, vlan_id, **kwargs: Any) -> bool:
        return any(v["vlan_id"] == vlan_id for v in self.scripts.get_vlans())
