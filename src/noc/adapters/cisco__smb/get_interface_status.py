# ----------------------------------------------------------------------
# Cisco.SMB.get_interface_status
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import CiscoSMBProfile


class Script(BaseGetInterfaceStatus[CiscoSMBProfile]):
    name = "Cisco.SMB.get_interface_status"

    rx_interface_status = re.compile(
        r"^(?P<interface>\S+).+\s+(?P<status>up|down)\s+", re.IGNORECASE
    )
    rx_digit = re.compile(r"^\d+$")

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        if interface:
            cmd = f"show interfaces status {interface}"
        else:
            cmd = "show interfaces status"

        for ll in self.cli(cmd).splitlines():
            match = self.rx_interface_status.match(ll)
            if match:
                r.append(
                    {
                        "interface": match.group("interface"),
                        "status": match.group("status").lower() == "up",
                    }
                )
        return cast("list[GetInterfaceStatusItem]", r)

    def execute_snmp(self, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        # Get interface status
        r = []
        # IF-MIB::ifName, IF-MIB::ifOperStatus
        for i, n, s in self.snmp.join(["1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"]):
            if n.startswith("stack-port") or n.startswith("Logical-int"):
                continue
            # ifOperStatus up(1)
            if self.rx_digit.match(n):
                n = "Vlan" + n
            r.append({"interface": n, "status": bool(int(s) == 1)})
        return cast("list[GetInterfaceStatusItem]", r)
