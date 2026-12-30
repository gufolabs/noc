# ----------------------------------------------------------------------
# 3Com.SuperStack.get_vlans
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import _3ComSuperStackProfile


class Script(BaseGetVlans[_3ComSuperStackProfile]):
    name = "3Com.SuperStack.get_vlans"
    rx_vlan = re.compile(
        r"^\s*(?P<vlan_id>\d+)[\s\t]+\d+[\s\t]+(?P<name>.*?)\s*$", re.MULTILINE | re.DOTALL
    )

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("bridge vlan summary all")
        return cast(
            "list[GetVlansItem]",
            [
                {"vlan_id": int(match.group("vlan_id")), "name": match.group("name")}
                for match in self.rx_vlan.finditer(vlans)
            ],
        )
