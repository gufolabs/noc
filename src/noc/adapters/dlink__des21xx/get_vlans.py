# ---------------------------------------------------------------------
# DLink.DES21xx.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import DLinkDES21xxProfile


class Script(BaseGetVlans[DLinkDES21xxProfile]):
    name = "DLink.DES21xx.get_vlans"
    cache = True
    rx_vlan = re.compile(
        r"VLAN_ID:(?P<vlanid>\d+)\n(VLAN name:(?P<vlanname>\S+)\n)*", re.MULTILINE | re.DOTALL
    )

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        for match in self.rx_vlan.finditer(self.cli("show vlan", cached=True)):
            d = {}
            d["vlan_id"] = int(match.group("vlanid"))
            if match.group("vlanname"):
                d["name"] = match.group("vlanname")
            r.append(d)
        return cast("list[GetVlansItem]", r)
