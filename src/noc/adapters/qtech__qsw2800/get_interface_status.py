# ---------------------------------------------------------------------
# Qtech.QSW.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import QtechQSW2800Profile


class Script(BaseGetInterfaceStatus[QtechQSW2800Profile]):
    name = "Qtech.QSW2800.get_interface_status"
    cache = True

    rx_interface_status = re.compile(
        r"^\s*(?P<interface>\S+)\s+is\s+(?:administratively\s+)?\S+, "
        r"line protocol is (?P<status>\S+)",
        re.MULTILINE,
    )

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        if interface:
            cmd = f"show interface {interface}"
        else:
            cmd = "show interface | include line"
        for match in self.rx_interface_status.finditer(self.cli(cmd)):
            iface = match.group("interface")
            if iface.startswith("Vlan") or iface.startswith("l2over"):
                continue
            r.append({"interface": iface, "status": match.group("status").lower() == "up"})
        return cast("list[GetInterfaceStatusItem]", r)
