# ---------------------------------------------------------------------
# HP.1905.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.add_vlan import BaseAddVlan

from .profile import HP1905Profile


class Script(BaseAddVlan[HP1905Profile]):
    name = "HP.1905.add_vlan"

    def execute(self, vlan_id, name, tagged_ports=None, **kwargs: Any) -> bool:
        raise NotImplementedError
