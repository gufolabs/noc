# ---------------------------------------------------------------------
# Opticin.OS.get_switchport
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_switchport import BaseGetSwitchport, GetSwitchportItem

from .profile import OpticinOSProfile


class Script(BaseGetSwitchport[OpticinOSProfile]):
    """
    Opticin.OS.get_switchport
    """

    name = "Opticin.OS.get_switchport"
    cache = True

    def execute(self, **kwargs: Any) -> list[GetSwitchportItem]:
        r = []
        # Get interfaces status
        for s in self.scripts.get_interface_status():
            name = s["interface"]
            status = s["status"]
            untagged = "1"
            swport = {
                "interface": name,
                "members": "",
                "802.1ad Tunnel": False,
                "802.1Q Enabled": False,
                "tagged": "",
                "status": bool(status),
                "untagged": untagged,
            }
            r.append(swport)
        return cast("list[GetSwitchportItem]", r)
