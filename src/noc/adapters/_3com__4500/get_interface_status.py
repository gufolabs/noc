# ---------------------------------------------------------------------
# 3Com.4500.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import _3Com4500Profile


class Script(BaseGetInterfaceStatus[_3Com4500Profile]):
    name = "3Com.4500.get_interface_status"

    rx_interface_status = re.compile(
        r"^(?P<interface>\S+)\s+(?P<status>UP|DOWN)\s+\S+\s+\S+\s+\S+\s+\d+\s*$", re.MULTILINE
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        # Try SNMP first
        """
        if self.has_snmp():
            try:
                for n, s in self.snmp.join_tables("1.3.6.1.2.1.31.1.1.1.1",
                    "1.3.6.1.2.1.2.2.1.8", bulk=True):  # IF-MIB
                    if 'Ethernet' in n:
                        if interface:
                            if n == interface.replace('Gi ', 'GigabitEthernet'):
                                r.append({
                                    "interface": n,
                                    "status": int(s) == 1
                                    })
                        else:
                            r.append({
                                "interface": n,
                                "status": int(s) == 1
                                })
                return r
            except TimeoutError:
                pass

        """
        # Fallback to CLI
        if interface:
            cmd = f"display interface {interface}"
        else:
            cmd = "display interface"
        r.extend(
            {"interface": match.group("interface"), "status": match.group("status") == "UP"}
            for match in self.rx_interface_status.finditer(self.cli(cmd))
        )
        if not r:
            if interface:
                cmd = f"display brief interface {interface}"
            else:
                cmd = "display brief interface"
            r.extend(
                {"interface": match.group("interface"), "status": match.group("status") == "UP"}
                for match in self.rx_interface_status.finditer(self.cli(cmd))
            )
        return cast("list[GetInterfaceStatusItem]", r)
