# ----------------------------------------------------------------------
# IGetRoutingTable interface
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Ge, Le, defaults

from .types import IP, RD, IfName, Prefix


class RouteProtocol(StrEnum):
    """Routing table route protocols"""

    LOCAL = "LOCAL"
    STATIC = "STATIC"
    DIRECT = "DIRECT"
    CONNECTED = "CONNECTED"
    AGGREGATE = "AGGREGATE"
    RIP = "RIP"
    EIGRP = "EIGRP"
    OSPFV2 = "OSPFv2"
    OSPFV3 = "OSPFv3"
    BGP = "BGP"
    ISIS = "ISIS"
    LDP = "LDP"
    RSVP = "RSVP"
    MPLS = "MPLS"
    MVPN = "MVPN"
    PIM = "PIM"
    VPLS = "VPLS"
    DVMRP = "DVMRP"
    KERNEL = "KERNEL"
    TUNNEL = "TUNNEL"


class RouteState(StrEnum):
    """Routing table route states"""

    LOCAL = "local"
    INTERNAL = "internal"
    EXTERNAL = "external"
    ACTIVE = "active"


class Afi(StrEnum):
    """Address family (routing table)"""

    IPV4 = "IPv4"
    IPV6 = "IPv6"


class TableType(StrEnum):
    """Routing table types"""

    VRF = "VRF"
    VPLS = "VPLS"
    VLL = "VLL"


class GetRoutingTablePrefixesRoute(TypedDict, total=False):
    next_hop: NotRequired[list[IP]]
    interface: NotRequired[IfName]
    protocol: Required[RouteProtocol]
    state: NotRequired[list[RouteState]]
    selected: Required[Annotated[bool, defaults(selected=True)]]
    metric: NotRequired[Annotated[Annotated[int, Ge(0)], defaults(metric=1)]]
    local_pref: NotRequired[Annotated[int, Ge(0), Le(4294967295)]]
    tag: NotRequired[int]
    mpls_labels: NotRequired[list[int]]
    as_path: NotRequired[list[Annotated[int, Ge(0), Le(4294967295)]]]


class GetRoutingTablePrefixes(TypedDict, total=False):
    prefix: Required[Prefix]
    afi: NotRequired[Afi]
    tag: NotRequired[int]
    route: Required[list[GetRoutingTablePrefixesRoute]]


class GetRoutingTable(TypedDict, total=False):
    forwarding_instance: Required[Annotated[str, defaults(forwarding_instance="default")]]
    virtual_router: NotRequired[str]
    type: Required[Annotated[TableType, defaults(type="VRF")]]
    rd: NotRequired[RD]
    prefixes: Required[list[GetRoutingTablePrefixes]]


class IGetRoutingTable(BaseInterface):
    returns = list[GetRoutingTable]
