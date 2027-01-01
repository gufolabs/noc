# ---------------------------------------------------------------------
# OS.Linux.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import OSLinuxProfile


class Script(BaseGetVlans[OSLinuxProfile]):
    name = "OS.Linux.get_vlans"

    rx_vlan = re.compile(r"^(?P<interface>\S+)\s+\|+\s+(?P<vlan>\d+)\s+\|+\s+\S+$", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        vconfig = self.cli("cat /proc/net/vlan/config")
        for vlan in self.rx_vlan.finditer(vconfig):
            vlan_id = vlan.group("vlan")
            if {"vlan_id": vlan_id} not in r:
                r.append({"vlan_id": vlan_id})
        if not r:
            msg = "Not implemented"
            raise Exception(msg)
        return cast("list[GetVlansItem]", r)
