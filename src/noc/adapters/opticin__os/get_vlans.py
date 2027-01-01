# ---------------------------------------------------------------------
# Opticin.OS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import operator
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import OpticinOSProfile

# NOC Modules


class Script(BaseGetVlans[OpticinOSProfile]):
    name = "Opticin.OS.get_vlans"
    cache = True
    rx_vlan_line = re.compile(
        r"^(?P<vlan_id>\d{1,4})\s+(?P<name>\S*\s+\S*)",
        re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )

    def execute_snmp(self, **kwargs: Any) -> list[GetVlansItem]:
        oids = {}
        # Get OID -> VLAN ID mapping
        for oid, v in self.snmp.getnext("1.3.6.1.2.1.17.7.1.4.2.1.3", bulk=True):  # dot1qVlanFdbId
            oids[oid.split(".")[-1]] = v
        # Get VLAN names
        result = []
        for oid, v in self.snmp.getnext(
            "1.3.6.1.2.1.17.7.1.4.3.1.1", bulk=True
        ):  # dot1qVlanStaticName
            o = oid.split(".")[-1]
            result.append({"vlan_id": int(oids[o]), "name": v.strip().rstrip("\x00")})
        return cast("list[GetVlansItem]", sorted(result, key=operator.itemgetter("vlan_id")))

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        vlans = self.cli("show vlan")
        return cast(
            "list[GetVlansItem]",
            [
                {"vlan_id": int(match.group("vlan_id")), "name": match.group("name")}
                for match in self.rx_vlan_line.finditer(vlans)
            ],
        )
