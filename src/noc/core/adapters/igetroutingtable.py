# ----------------------------------------------------------------------
# IGetRoutingTable interface
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Ge, Le, defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IP, RD, IfName, Prefix


class RouteProtocol(StrEnum):
    """Routing table route protocols.

    Attributes:
        LOCAL: local address
        STATIC: static route
        DIRECT: directly connected (short alias)
        CONNECTED: connected route
        AGGREGATE: aggregate (summary) route
        RIP: Routing Information Protocol
        EIGRP: Enhanced Interior Gateway Routing Protocol
        OSPFV2: OSPFv2
        OSPFV3: OSPFv3
        BGP: Border Gateway Protocol
        ISIS: IS-IS
        LDP: Label Distribution Protocol
        RSVP: RSVP-TE
        MPLS: MPLS
        MVPN: multipoint VPN (mVPN)
        PIM: Protocol Independent Multicast
        VPLS: VPLS route
        DVMRP: Distance Vector Multicast Routing Protocol
        KERNEL: kernel route
        TUNNEL: tunnel route
    """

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
    """Routing table route states.

    Attributes:
        LOCAL: local
        INTERNAL: internal (intra-domain)
        EXTERNAL: external (inter-domain)
        ACTIVE: active (installed in the forwarding table)
    """

    LOCAL = "local"
    INTERNAL = "internal"
    EXTERNAL = "external"
    ACTIVE = "active"


class Afi(StrEnum):
    """Address family (routing table).

    Attributes:
        IPV4: IPv4 unicast
        IPV6: IPv6 unicast
    """

    IPV4 = "IPv4"
    IPV6 = "IPv6"


class TableType(StrEnum):
    """Routing table types.

    Attributes:
        VRF: L3 VPN (VRF) table
        VPLS: VPLS table
        VLL: VLL (EVPL) table
    """

    VRF = "VRF"
    VPLS = "VPLS"
    VLL = "VLL"


class GetRoutingTablePrefixesRoute(TypedDict, total=False):
    """Single route entry for a prefix.

    Attributes:
        next_hop: list of next-hop addresses
        interface: outgoing interface
        protocol: route protocol (RouteProtocol)
        state: route states (RouteState)
        selected: selected (installed in the forwarding table)
        metric: route metric
        local_pref: local preference
        tag: route tag
        mpls_labels: MPLS label stack
        as_path: BGP AS_PATH
    """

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
    """Prefix with its route entries.

    Attributes:
        prefix: IP prefix
        afi: address family (Afi)
        tag: route tag
        route: list of route entries
    """

    prefix: Required[Prefix]
    afi: NotRequired[Afi]
    tag: NotRequired[int]
    route: Required[list[GetRoutingTablePrefixesRoute]]


class GetRoutingTable(TypedDict, total=False):
    """Script result: routing table of a forwarding instance.

    Attributes:
        forwarding_instance: VRF name ("default" for global table)
        virtual_router: virtual router name (MPLS VPN)
        type: table type (TableType)
        rd: Route Distinguisher
        prefixes: list of prefixes with routes
    """

    forwarding_instance: Required[Annotated[str, defaults(forwarding_instance="default")]]
    virtual_router: NotRequired[str]
    type: Required[Annotated[TableType, defaults(type="VRF")]]
    rd: NotRequired[RD]
    prefixes: Required[list[GetRoutingTablePrefixes]]


class IGetRoutingTable(BaseInterface):
    """Routing tables."""

    returns = list[GetRoutingTable]


class BaseGetRoutingTable[Q: BaseProfile = BaseProfile](BaseScript[list[GetRoutingTable], Q]):
    """Get routing tables.

    Result is a list of routing tables (per VRF/VPLS) with prefixes
    and their route entries (next hops, protocols, attributes).
    """

    def execute(self, **kwargs: Any) -> list[GetRoutingTable]:
        return super().execute(**kwargs)

    interface = IGetRoutingTable
