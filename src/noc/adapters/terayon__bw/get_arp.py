# ---------------------------------------------------------------------
# Terayon.BW.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetarp import BaseGetARP, GetARPItem

from .profile import TerayonBWProfile


class Script(BaseGetARP[TerayonBWProfile]):
    name = "Terayon.BW.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+"
        r"(?P<mac>\S+)\s+N/A\s+(?P<interface>\S+)\s+dynamic",
        re.MULTILINE,
    )

    def execute(self, interface=None) -> list[GetARPItem]:
        r = []
        for match in self.rx_line.finditer(self.cli("show ip arp")):
            if interface is not None and interface != match.group("interface"):
                continue
            r.append(match.groupdict())
        return r
