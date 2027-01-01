# ----------------------------------------------------------------------
# Raisecom.RCIOS.get_arp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import RaisecomRCIOSProfile


class Script(BaseGetARP[RaisecomRCIOSProfile]):
    name = "Raisecom.RCIOS.get_arp"

    rx_line = re.compile(
        r"^\s*(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<mac>\S+)\s+(:?D|S|P)\s+\S+\s+\S+\s+(:?R|S|D|P)\s+\S+\s+(?P<interface>\S+)?",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        return cast(
            "list[GetARPItem]",
            [
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface"),
                }
                for match in self.rx_line.finditer(self.cli("show arp"))
            ],
        )
