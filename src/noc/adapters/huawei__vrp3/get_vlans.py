# ---------------------------------------------------------------------
# Huawei.VRP3.get_vlans
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import HuaweiVRP3Profile


class Script(BaseGetVlans[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.get_vlans"
    rx_vlan1 = re.compile(r"^\s+(?P<vlanid>\d+)\s+\d+\s+\d+\s+\S+", re.MULTILINE | re.DOTALL)
    rx_vlan2 = re.compile(r"^\s+\d+\s+(?P<vlanid>\d+)\s+\d+\s+\d+", re.MULTILINE | re.DOTALL)
    rx_vlan3 = re.compile(r"^\s+Inband VLAN is\s+(?P<vlanid>\d+)", re.MULTILINE)

    def execute_cli(self, **kwargs) -> list[GetVlansItem]:
        r = []
        if self.is_ma5103:
            return cast("list[GetVlansItem]", r)
        try:
            c = self.cli("show vlan all")
            for match in self.rx_vlan1.finditer(c):
                if int(match.group("vlanid")) == 1:
                    continue
                r.append({"vlan_id": int(match.group("vlanid"))})
        except self.CLISyntaxError:
            c = self.cli("show vlan 0")
            for match in self.rx_vlan2.finditer(c):
                if int(match.group("vlanid")) == 1:
                    continue
                r.append({"vlan_id": int(match.group("vlanid"))})
            with suppress(Exception), self.configure():
                c = self.cli("show nms")
                match = self.rx_vlan3.search(c)
                if match:
                    r.append({"vlan_id": int(match.group("vlanid"))})
        return cast("list[GetVlansItem]", r)
