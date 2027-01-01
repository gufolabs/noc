# ---------------------------------------------------------------------
# Zyxel.ZyNOS_EE.get_vlans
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

from .profile import ZyxelZyNOSEEProfile


class Script(BaseGetVlans[ZyxelZyNOSEEProfile]):
    name = "Zyxel.ZyNOS_EE.get_vlans"
    rx_vlan = re.compile(
        r"^\s+\d+\s+(?P<vlanname>\S+)\s+(?P<vlanid>\S+).", re.MULTILINE | re.DOTALL
    )

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                for vid, name in self.snmp.join_tables(
                    "1.3.6.1.2.1.17.7.1.4.2.1.3", "1.3.6.1.2.1.17.7.1.4.3.1.1"
                ):
                    r.append({"vlan_id": vid, "name": name})
                return cast("list[GetVlansItem]", r)
        r = []
        svlan = self.cli("sys sw vlan1q svlan list")
        for match in self.rx_vlan.finditer(svlan):
            r.append({"vlan_id": int(match.group("vlanid")), "name": match.group("vlanname")})
        return cast("list[GetVlansItem]", r)
