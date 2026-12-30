# ---------------------------------------------------------------------
# Terayon.BW.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import TerayonBWProfile


class Script(BaseGetARP[TerayonBWProfile]):
    name = "Terayon.BW.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+"
        r"(?P<mac>\S+)\s+N/A\s+(?P<interface>\S+)\s+dynamic",
        re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        for match in self.rx_line.finditer(self.cli("show ip arp")):
            if interface is not None and interface != match.group("interface"):
                continue
            r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
