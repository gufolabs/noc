# ---------------------------------------------------------------------
# SKS.SKS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import SKSSKSProfile


class Script(BaseGetVlans[SKSSKSProfile]):
    name = "SKS.SKS.get_vlans"

    rx_vlan = re.compile(r"^\s*(?P<vlan_id>\d+)\s+(?P<name>\S+)", re.MULTILINE)
    rx_status = re.compile(r"VLAN\s+Status\s+Name\s+Ports", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        c = self.cli("show vlan")
        if bool(self.rx_status.search(c)):
            t = parse_table(c, allow_wrap=True)
            r.extend({"vlan_id": i[0], "name": i[2]} for i in t)
        else:
            r.extend(match.groupdict() for match in self.rx_vlan.finditer(c))
        return cast("list[GetVlansItem]", r)
