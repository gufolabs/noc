# ---------------------------------------------------------------------
# Generic.Host.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import operator
from typing import cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.mib import mib

from .profile import GenericHostProfile

# NOC Modules


class Script(BaseGetVlans[GenericHostProfile]):
    name = "Generic.Host.get_vlans"

    def execute_snmp(self, **kwargs) -> list[GetVlansItem]:
        result = []
        oids = {}
        # Get OID -> VLAN ID mapping
        # dot1qVlanFdbId
        for oid, v in self.snmp.getnext(mib["Q-BRIDGE-MIB::dot1qVlanFdbId"]):
            if not v:
                continue
            oids[oid.split(".")[-1]] = v
        if oids:
            # Get VLAN names
            # dot1qVlanStaticName
            for oid, v in self.snmp.getnext(mib["Q-BRIDGE-MIB::dot1qVlanStaticName"]):
                o = oid.split(".")[-1]
                result.append({"vlan_id": int(oids[o]), "name": v.strip().rstrip("\x00")})
        else:
            tmp_vlan = []
            # dot1qVlanStaticName
            for oid, v in self.snmp.getnext(mib["Q-BRIDGE-MIB::dot1qVlanStaticEntry"]):
                vlan_id = int(oid.split(".")[-1])
                if vlan_id in tmp_vlan:
                    break
                result.append({"vlan_id": vlan_id, "name": v.strip().rstrip("\x00")})
                tmp_vlan.append(vlan_id)
        if result:
            return cast("list[GetVlansItem]", sorted(result, key=operator.itemgetter("vlan_id")))
        raise NotImplementedError
