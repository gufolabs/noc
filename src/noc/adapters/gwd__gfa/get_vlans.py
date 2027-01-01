# ---------------------------------------------------------------------
# GWD.GFA.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import GWDGFAProfile

# NOC Modules


class Script(BaseGetVlans[GWDGFAProfile]):
    name = "GWD.GFA.get_vlans"
    cache = True

    rx_vlan = re.compile(
        r"^Interface VLAN (?P<name>\S+) is \S+\.\s*\n"
        r"^\s+Physical status is \S+, administrator status is \S+\.\s*\n"
        r"(^\s+Interface description: .+?\s*\n)?"
        r"^\s+MTU \d+ bytes\.\s*\n"
        r"(^\s+IP address:\s*\n)?"
        r"(^\s+\S+\s*\n)?"
        r"^\s+IP binding \S+\.\s*\n"
        r"^\s+MulitiCast Flood Mode is \d+\.\s*\n"
        r"^\s+Vlan id is (?P<vlan_id>\d+)\.\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        vlans = self.cli("show vlan", cached=True)
        r.extend(match.groupdict() for match in self.rx_vlan.finditer(vlans))
        return cast("list[GetVlansItem]", r)
