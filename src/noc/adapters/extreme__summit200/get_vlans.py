# ---------------------------------------------------------------------
# Extreme.Summit200.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import ExtremeSummit200Profile


class Script(BaseGetVlans[ExtremeSummit200Profile]):
    name = "Extreme.Summit200.get_vlans"

    rx_vlan = re.compile(r"^(?P<name>\S+)\s+(?P<vlan_id>\d{1,4})\s", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("show vlan", cached=True)
        r.extend(match.groupdict() for match in self.rx_vlan.finditer(v))
        return cast("list[GetVlansItem]", r)
