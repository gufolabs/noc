# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_interface_status"
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import MikroTikRouterOSProfile


class Script(BaseGetInterfaceStatus[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_interface_status"

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        ifaces = []
        # Fill interfaces
        for n, f, r in self.cli_detail("/interface print detail without-paging"):
            iface = {"interface": r["name"], "status": "R" in f}
            if (interface is not None) and (interface == r["name"]):
                return cast("list[GetInterfaceStatusItem]", [iface])
            ifaces.append(iface)
        return cast("list[GetInterfaceStatusItem]", ifaces)
