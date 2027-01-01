# ---------------------------------------------------------------------
# Rotek.RTBSv1.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import RotekRTBSv1Profile


class Script(BaseGetInterfaceStatus[RotekRTBSv1Profile]):
    name = "Rotek.RTBSv1.get_interface_status"

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem] | None:
        r = []
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                for i, n, s in self.snmp.join(["1.3.6.1.2.1.2.2.1.2", "1.3.6.1.2.1.2.2.1.8"]):
                    iface = n
                    if interface is not None:
                        if interface == iface:
                            r = [{"interface": iface, "status": int(s) == 1}]
                    else:
                        r.append({"interface": iface, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem] | None", r)
