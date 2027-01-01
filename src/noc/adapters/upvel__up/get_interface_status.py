# ---------------------------------------------------------------------
# Upvel.UP.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem
from noc.core.text import parse_table

from .profile import UpvelUPProfile


class Script(BaseGetInterfaceStatus[UpvelUPProfile]):
    name = "Upvel.UP.get_interface_status"

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        v = self.cli("show interface * status", cached=True)
        for i in parse_table(v):
            ifname = i[0]
            status = i[6] != "Down"
            if (interface is not None) and (interface == ifname):
                return [{"interface": ifname, "status": status}]
            r.append({"interface": ifname, "status": status})
        return cast("list[GetInterfaceStatusItem]", r)
