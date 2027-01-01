# ---------------------------------------------------------------------
# f5.BIGIP.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import f5BIGIPProfile


class Script(BaseGetVlans[f5BIGIPProfile]):
    name = "f5.BIGIP.get_vlans"
    cache = True

    rx_tag = re.compile(r"Tag\s+(?P<tag>\d+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("show /net vlan -hidden")
        for h, data in self.parse_blocks(v):
            if h.startswith("Net::Vlan: "):
                match = self.rx_tag.search(data)
                if match:
                    r.append({"vlan_id": match.group("tag"), "name": h[11:]})
        return cast("list[GetVlansItem]", r)
