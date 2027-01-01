# ---------------------------------------------------------------------
# HP.1905.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import HP1905Profile


class Script(BaseGetInterfaceStatus[HP1905Profile]):
    name = "HP.1905.get_interface_status"

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                for n, s in self.snmp.join_tables(
                    "1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"
                ):  # IF-MIB
                    if n[:3] == "Aux" or n[:4] == "Vlan" or n[:10] == "InLoopBack":
                        continue
                    if interface:
                        if n == interface:
                            r.append({"interface": n, "status": int(s) == 1})
                    else:
                        r.append({"interface": n, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)

        # Fallback to CLI
        msg = "Not implemented"
        raise Exception(msg)
