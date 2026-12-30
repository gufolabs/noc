# ---------------------------------------------------------------------
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import TPLinkT2600GProfile


class Script(BaseGetInterfaceStatus[TPLinkT2600GProfile]):
    name = "TPLink.T2600G.get_interface_status"

    def execute_snmp(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        for n, s in self.snmp.join_tables(
            "1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"
        ):  # IF-MIB
            if n[:3] == "AUX" or n[:4] == "Vlan" or n[:4] == "port":
                continue
            n = self.profile.convert_interface_name(n)
            if interface:
                if n == interface:
                    r.append({"interface": n, "status": int(s) == 1})
            else:
                r.append({"interface": n, "status": int(s) == 1})
        return cast("list[GetInterfaceStatusItem]", r)
