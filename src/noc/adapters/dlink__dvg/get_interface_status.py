# ---------------------------------------------------------------------
# DLink.DVG.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import DLinkDVGProfile


class Script(BaseGetInterfaceStatus[DLinkDVGProfile]):
    name = "DLink.DVG.get_interface_status"

    def execute_snmp(self, **kwargs) -> list[GetInterfaceStatusItem]:
        r = []
        # Only one way: SNMP.
        for i, n, s in self.snmp.join(["1.3.6.1.2.1.2.2.1.2", "1.3.6.1.2.1.2.2.1.8"]):
            if n[:3] == "eth" or n[:3] == "gre":
                r.append({"interface": n, "status": int(s) == 1})
        return cast("list[GetInterfaceStatusItem]", r)
