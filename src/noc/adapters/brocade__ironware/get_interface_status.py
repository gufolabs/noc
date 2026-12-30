# ---------------------------------------------------------------------
# Brocade.IronWare.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import BrocadeIronWareProfile


class Script(BaseGetInterfaceStatus[BrocadeIronWareProfile]):
    name = "Brocade.IronWare.get_interface_status"
    rx_interface_status = re.compile(r"^(?P<interface>\S+)\s+(?P<status>\S+).+$", re.IGNORECASE)

    def execute_snmp(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        # IF-MIB::ifName, IF-MIB::ifOperStatus
        for i, n, s in self.snmp.join(["1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"]):
            # ifOperStatus up(1)
            r.append({"interface": n, "status": int(s) == 1})
        return cast("list[GetInterfaceStatusItem]", r)

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        if interface:
            cmd = f"show interface brief | include ^{interface}"
        else:
            cmd = "show interface brief | excl Port"

        for ln in self.cli(cmd).splitlines():
            ln = ln.replace("Disabled", " Disabled ")
            ln = ln.replace("Up", " Up ")
            ln = ln.replace("DisabN", " Disabled N")
            match = self.rx_interface_status.match(ln)
            if match:
                r.append(
                    {
                        "interface": match.group("interface"),
                        "status": match.group("status").lower() == "up",
                    }
                )
        return cast("list[GetInterfaceStatusItem]", r)
