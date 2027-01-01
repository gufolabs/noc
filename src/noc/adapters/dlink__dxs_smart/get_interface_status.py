# ---------------------------------------------------------------------
# DLink.DxS_Smart.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import DLinkDxSSmartProfile


class Script(BaseGetInterfaceStatus[DLinkDxSSmartProfile]):
    name = "DLink.DxS_Smart.get_interface_status"
    always_prefer = "S"

    def execute_snmp(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        for n, s in self.snmp.join_tables(
            "1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"
        ):  # IF-MIB
            if n[:3] == "Aux" or n[:4] == "Vlan" or n[:11] == "InLoopBack":
                continue
            if n[:6] == "Slot0/":
                n = n[6:]
            if interface:
                if n == interface:
                    r.append({"interface": n, "status": int(s) == 1})
            else:
                r.append({"interface": n, "status": int(s) == 1})
        return cast("list[GetInterfaceStatusItem]", r)

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        ports = self.profile.get_ports(self, interface)
        for p in ports:
            if interface is not None:
                if interface == p["port"]:
                    return [{"interface": interface, "status": p["status"]}]
            else:
                r.append({"interface": p["port"], "status": p["status"]})
        return cast("list[GetInterfaceStatusItem]", r)
