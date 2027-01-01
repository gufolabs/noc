# ---------------------------------------------------------------------
# Planet.WGSD.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.mib import mib

from .profile import PlanetWGSDProfile


class Script(BaseGetVlans[PlanetWGSDProfile]):
    name = "Planet.WGSD.get_vlans"

    rx_vlan = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+(?P<name>.+?)\s+(\S+|)\s+\S+\s+\S+\s*$", re.MULTILINE
    )

    def execute_snmp(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        for vlan, name in self.snmp.join_tables(
            mib["Q-BRIDGE-MIB::dot1qVlanFdbId"], mib["Q-BRIDGE-MIB::dot1qVlanStaticName"]
        ):
            r.append({"vlan_id": vlan, "name": name})
        return cast("list[GetVlansItem]", r)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        for match in self.rx_vlan.finditer(self.cli("show vlan")):
            if match.group("name") != "-":
                r.append(match.groupdict())
            else:
                r.append({"vlan_id": int(match.group("vlan_id"))})
        return cast("list[GetVlansItem]", r)
