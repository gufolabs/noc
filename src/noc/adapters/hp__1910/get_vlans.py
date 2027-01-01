# ---------------------------------------------------------------------
# HP.1910.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import HP1910Profile


class Script(BaseGetVlans[HP1910Profile]):
    name = "HP.1910.get_vlans"

    rx_vlan = re.compile(r"^\s*VLAN ID: (?P<vlan>\d+)$")
    rx_name = re.compile(r"^\s*Name: (?P<name>.+)$")

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        # Try snmp first
        """
        # Not working
        if self.has_snmp():
            try:
                for vlan, name in self.snmp.join_tables(
                    "1.3.6.1.2.1.17.7.1.4.2.1.3",
                    "1.3.6.1.2.1.17.7.1.4.3.1.1"):
                    r.append({
                        "vlan_id": vlan,
                        "name": name
                        })
                return r
            except TimeoutError:
                pass
        """

        # Fallback to CLI
        vlans = self.cli("display vlan all")
        vlans = vlans.splitlines()
        for i in range(len(vlans)):
            match_v = self.rx_vlan.search(vlans[i])
            if match_v:
                i += 1
                while not self.rx_name.search(vlans[i]):
                    i += 1
                match_n = self.ensure_search(self.rx_name, vlans[i])
                r.append({"vlan_id": int(match_v.group("vlan")), "name": match_n.group("name")})
        return cast("list[GetVlansItem]", r)
