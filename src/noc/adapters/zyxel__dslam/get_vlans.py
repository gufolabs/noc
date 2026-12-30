# ---------------------------------------------------------------------
# Zyxel.DSLAM.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import ZyxelDSLAMProfile


class Script(BaseGetVlans[ZyxelDSLAMProfile]):
    name = "Zyxel.DSLAM.get_vlans"

    rx_vlan1 = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+\S+\s+\S+(\s+[XF]+)?\s*(?P<name>.*)$", re.MULTILINE
    )
    rx_vlan2 = re.compile(r"^\s*(?P<vlan_id>\d+)\s+(?P<name>.+)\s*$", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        try:
            for match in self.rx_vlan1.finditer(self.cli("vlan show")):
                vid = int(match.group("vlan_id"))
                if vid == 1:
                    continue
                name = match.group("name")
                if name != "":
                    r.append({"vlan_id": vid, "name": name})
                else:
                    r.append({"vlan_id": vid})
        except self.CLISyntaxError:
            try:
                v = self.cli("switch vlan show *")
            except self.CLISyntaxError:
                v = self.cli("vlan1q vlan status")
            for match in self.rx_vlan2.finditer(v):
                vid = int(match.group("vlan_id"))
                if vid == 1:
                    continue
                name = match.group("name")
                if not name.startswith("-"):
                    r.append({"vlan_id": vid, "name": name})
                else:
                    r.append({"vlan_id": vid})
        return cast("list[GetVlansItem]", r)
