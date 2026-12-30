# ---------------------------------------------------------------------
# DLink.DxS.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import DLinkDxSProfile


class Script(BaseGetInterfaceStatus[DLinkDxSProfile]):
    name = "DLink.DxS.get_interface_status"

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                for i, n, s in self.snmp.join(["1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"]):
                    if "/" in n:
                        iface = n.split("/")[1]
                        if interface is not None:
                            if interface == iface:
                                r = [{"interface": iface, "status": int(s) == 1}]
                        else:
                            r.append({"interface": iface, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)

        # Fallback to CLI
        ports = self.profile.get_ports(self, interface)
        for p in ports:
            if interface is not None:
                if interface == p["port"]:
                    return [{"interface": interface, "status": p["status"]}]
            else:
                r.append({"interface": p["port"], "status": p["status"]})
        return cast("list[GetInterfaceStatusItem]", r)
