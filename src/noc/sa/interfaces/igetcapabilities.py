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

from .base import StringListParameter


class Capability(StrEnum):
    """Discovery capability sections (IGetCapabilities "only" filter)"""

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
    only = StringListParameter(choices=[c.value for c in Capability], required=False)
    returns = dict[str, Any]
