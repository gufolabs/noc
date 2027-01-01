# ---------------------------------------------------------------------
# Raisecom.ROS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import RaisecomROSProfile


class Script(BaseGetARP[RaisecomROSProfile]):
    name = "Raisecom.ROS.get_arp"

    rx_line = re.compile(
        r"^\s*(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+(?P<mac>\S+)\s+(\S+\s+)?"
        r"(?P<interface>\d+)(\s+dynamic\s+\d+)?\s*\n",
        re.MULTILINE,
    )

    rx_line1 = re.compile(
        r"^\s*(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+(?P<mac>\S+)\s+"
        r"(?P<interface>vlan?\d+)\s+\d+\s+dynamic\s+\d+\s+REACHABLE\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        v = self.cli("show arp")
        if not self.is_iscom2624g:
            r.extend(
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": f"ip{match.group('interface')}",
                }
                for match in self.rx_line.finditer(v)
            )
        else:
            r.extend(match.groupdict() for match in self.rx_line1.finditer(v))
        return cast("list[GetARPItem]", r)
