# ---------------------------------------------------------------------
# Qtech.QSW.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import QtechQSWProfile


class Script(BaseGetInterfaceStatus[QtechQSWProfile]):
    name = "Qtech.QSW.get_interface_status"

    rx_interface_status = re.compile(
        r"^(?P<interface>\S+)\s+(\S+|)\s+(?P<status>(up|down))\s", re.MULTILINE
    )
    rx_interface_status1 = re.compile(r"^(?P<interface>\S+)\s+(?P<status>UP|DOWN)", re.MULTILINE)

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                for i, n, s in self.snmp.join(
                    ["1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"]
                ):  # IF-MIB
                    if n[:1] == "e" or n[:1] == "g" or n[:1] == "t":
                        if interface:
                            if n == interface:
                                r.append({"interface": n, "status": int(s) == 1})
                        else:
                            r.append({"interface": n, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)

        # Fallback to CLI
        if interface:
            cmd = f"show interface brief ethernet {interface[1:]}"
        else:
            cmd = "show interface brief"
        try:
            c = self.cli(cmd)
            for match in self.rx_interface_status.finditer(c):
                iface = match.group("interface")
                if iface[:1] == "e" or iface[:1] == "g" or iface[:1] == "t":
                    r.append({"interface": iface, "status": match.group("status") == "up"})
        except self.CLISyntaxError:
            if interface:
                cmd = f"show interface ethernet {interface} status"
            else:
                cmd = "show interface ethernet status"
            c = self.cli(cmd)
            for match in self.rx_interface_status1.finditer(c):
                iface = match.group("interface")
                r.append({"interface": iface, "status": match.group("status") == "UP"})

        return cast("list[GetInterfaceStatusItem]", r)
