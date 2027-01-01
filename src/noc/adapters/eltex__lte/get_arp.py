# ---------------------------------------------------------------------
# Eltex.LTE.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import EltexLTEProfile


class Script(BaseGetARP[EltexLTEProfile]):
    name = "Eltex.LTE.get_arp"
    cache = True

    rx_line = re.compile(
        r"^\s*\d+\s+port\s+(?P<interface>\d+)\s+(?P<mac>\S+)\s+(?P<ip>\d+\S+)", re.MULTILINE
    )
    rx_line2 = re.compile(
        r"^\s*(?P<vlan>\d+)\s+(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+(?P<interface>\S+\s\d+)\s+",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        with self.profile.switch(self):
            try:
                arp = self.cli("show arp", cached=True)
                for match in self.rx_line.finditer(arp):
                    if match.group("mac") == "00:00:00:00:00:00":
                        r.append({"ip": match.group("ip"), "mac": None, "interface": None})
                    else:
                        r.append(match.groupdict())
            except self.CLISyntaxError:
                arp = self.cli("show ip arp table", cached=True)
                for match in self.rx_line2.finditer(arp):
                    if match.group("mac") == "00:00:00:00:00:00":
                        r.append({"ip": match.group("ip"), "mac": None, "interface": None})
                    else:
                        r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
