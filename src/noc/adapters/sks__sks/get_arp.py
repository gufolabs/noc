# ---------------------------------------------------------------------
# SKS.SKS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import SKSSKSProfile


class Script(BaseGetARP[SKSSKSProfile]):
    name = "SKS.SKS.get_arp"
    rx_line1 = re.compile(
        r"^vlan \d+\s+(?P<interface>\S+)\s+"
        r"(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+(?P<mac>\S+)\s+\S+\s*$",
        re.MULTILINE,
    )
    rx_line2 = re.compile(
        r"^\s+IP\s+(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+(?:\d+|-)\s+"
        r"(?P<mac>\S+)\s+\S+\s+(?P<interface>\S+?)(\(\S+\))?\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        c = self.cli("show arp")
        for match in self.rx_line1.finditer(c):
            if interface is not None and interface != match.group("interface"):
                continue
            r.append(match.groupdict())
        if not r:
            for match in self.rx_line2.finditer(c):
                if interface is not None and interface != match.group("interface"):
                    continue
                r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
