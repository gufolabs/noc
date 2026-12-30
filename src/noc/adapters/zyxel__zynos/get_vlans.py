# ---------------------------------------------------------------------
# Zyxel.ZyNOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import ZyxelZyNOSProfile


class Script(BaseGetVlans[ZyxelZyNOSProfile]):
    name = "Zyxel.ZyNOS.get_vlans"

    rx_vlan = re.compile(r"^\s*\d+\s+(?P<vlan_id>\d+)\s+", re.MULTILINE)
    rx_vlan_name = re.compile(r"^\s+Name\s+:(?P<name>.*)$", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                for i, vid, name in self.snmp.join(
                    ["1.3.6.1.2.1.17.7.1.4.2.1.3", "1.3.6.1.2.1.17.7.1.4.3.1.1"]
                ):
                    if name is not None:
                        r.append({"vlan_id": vid, "name": name})
                    else:
                        r.append({"vlan_id": vid})
                return cast("list[GetVlansItem]", r)

        vlans = self.cli("show vlan")
        r = []
        for match in self.rx_vlan.finditer(vlans):
            vid = int(match.group("vlan_id"))
            vn = self.cli(f"show vlan {int(vid)}")
            match_name = self.ensure_search(self.rx_vlan_name, vn)
            name = match_name.group("name")
            if name != "":
                r.append({"vlan_id": vid, "name": name})
            else:
                r.append({"vlan_id": vid})
        return cast("list[GetVlansItem]", r)
