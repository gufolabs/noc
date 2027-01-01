# ---------------------------------------------------------------------
# Iskratel.ESCOM.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import IskratelESCOMProfile


class Script(BaseGetARP[IskratelESCOMProfile]):
    name = "Iskratel.ESCOM.get_arp"
    rx_line = re.compile(
        r"^vlan \d+\s+(?P<interface>\S+)\s+"
        r"(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+"
        r"(?P<mac>\S+)\s+\S+\s*$",
        re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        for match in self.rx_line.finditer(self.cli("show arp")):
            if (interface is not None) and (interface != match.group("interface")):
                continue
            r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
