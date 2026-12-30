# ----------------------------------------------------------------------
# 3Com.SuperStack3.get_interface_status
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import _3ComSuperStack3Profile


class Script(BaseGetInterfaceStatus[_3ComSuperStack3Profile]):
    name = "3Com.SuperStack3.get_interface_status"

    rx_line = re.compile(r"^(?P<interface>\d+\:\d+)\s+(?P<status>Active|Inactive)", re.MULTILINE)

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                # IF-MIB::ifName, IF-MIB::ifOperStatus
                for i, n, s in self.snmp.join(["1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"]):
                    if interface and interface == self.profile.convert_interface_name(n):
                        return [{"interface": n, "status": int(s) == 1}]
                    r.append({"interface": n, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)
        # Fallback to CLI
        r = []
        if interface:
            cmd = f"bridge port summary {interface}"
        else:
            cmd = "bridge port summary all"
        for match in self.rx_line.finditer(self.cli(cmd)):
            r.append(
                {"interface": match.group("interface"), "status": match.group("status") == "Active"}
            )
        return cast("list[GetInterfaceStatusItem]", r)
