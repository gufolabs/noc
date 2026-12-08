# ---------------------------------------------------------------------
# IGetCapabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import StringListParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class Capability(StrEnum):
    """Discovery capability sections (IGetCapabilities "only" filter).

    Attributes:
        SNMP: SNMP capabilities
        SNMP_V1: SNMPv1 support
        SNMP_V2C: SNMPv2c support
        BFD: BFD (L2)
        CDP: Cisco Discovery Protocol
        FDP: Foundry Discovery Protocol
        HUAWEI_NDP: Huawei NDP
        LACP: Link Aggregation Control Protocol
        LLDP: Link Layer Discovery Protocol
        OAM: OAM (Ethernet OAM)
        REP: REP (RSTP-based ring protocol)
        STP: Spanning Tree Protocol
        UDLD: Unique Identification Link Detection Protocol
        HSRP: Hot Standby Router Protocol
        VRRP: Virtual Router Redundancy Protocol
        VRRPV3: VRRPv3
        BGP: BGP
        OSPF: OSPF
        OSPFV3: OSPFv3
        ISIS: IS-IS
        LDP: Label Distribution Protocol
        RSVP: RSVP-TE
    """

    # SNMP sections
    SNMP = "snmp"
    SNMP_V1 = "snmp_v1"
    SNMP_V2C = "snmp_v2c"
    # L2 sections
    BFD = "bfd"
    CDP = "cdp"
    FDP = "fdp"
    HUAWEI_NDP = "huawei_ndp"
    LACP = "lacp"
    LLDP = "lldp"
    OAM = "oam"
    REP = "rep"
    STP = "stp"
    UDLD = "udld"
    # L3 sections
    HSRP = "hsrp"
    VRRP = "vrrp"
    VRRPV3 = "vrrpv3"
    BGP = "bgp"
    OSPF = "ospf"
    OSPFV3 = "ospfv3"
    ISIS = "isis"
    LDP = "ldp"
    RSVP = "rsvp"


class IGetCapabilities(BaseInterface):
    """Device capabilities."""

    only = StringListParameter(choices=[c.value for c in Capability], required=False)
    returns = dict[str, Any]


class BaseGetCapabilities[Q: BaseProfile = BaseProfile](BaseScript[dict[str, Any], Q]):
    """Get device capabilities.

    Result is a free-form dict of capability sections (SNMP, L2/L3
    protocols). Supports the "only" filter to fetch specific sections.
    Discovery uses the result to populate object capabilities and to
    select applicable discovery checks.
    """

    def execute(self, *, only: list[str] | None = None, **kwargs: Any) -> dict[str, Any]:
        return super().execute(only=only, **kwargs)

    interface = IGetCapabilities
