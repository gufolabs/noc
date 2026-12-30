# ---------------------------------------------------------------------
# Force10.FTOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import operator
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import Force10FTOSProfile


class Script(BaseGetVlans[Force10FTOSProfile]):
    name = "Force10.FTOS.get_vlans"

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
            result.append({"vlan_id": int(oids[o]), "name": v.strip()})
        return cast("list[GetVlansItem]", sorted(result, key=operator.itemgetter("vlan_id")))

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        return [{"vlan_id": x[0], "name": x[1]} for x in parse_table(self.cli("show vlan brief"))]
