# ---------------------------------------------------------------------
# IGetInterfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import MACAddressParameter
from noc.core.interface.schema import Aliases, Ge, Labels, Le, VLANStack, defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IP, MAC, RD, VLANID, IfName, IPv4Prefix, IPv6Prefix

# MACAddressParameter is re-exported: imported by adapters
__all__ = ["IGetInterfaces", "MACAddressParameter"]


class RoutingProtocol(StrEnum):
    """L3 routing protocols (per subinterface enabled_protocols).

    Attributes:
        ISIS: IS-IS interior gateway protocol
        OSPF: Open Shortest Path First
        RIP: Routing Information Protocol
        EIGRP: Enhanced Interior Gateway Routing Protocol
        OSPFV3: OSPF for IPv6
        BGP: Border Gateway Protocol
        LDP: Label Distribution Protocol
        RSVP: Resource Reservation Protocol
        PIM: Protocol Independent Multicast
        DVMRP: Distance Vector Multicast Routing Protocol
        IGMP: Internet Group Management Protocol
        VRRP: Virtual Router Redundancy Protocol
        SRRP: SRRP
        BFD: Bidirectional Forwarding Detection
    """

    ISIS = "ISIS"
    OSPF = "OSPF"
    RIP = "RIP"
    EIGRP = "EIGRP"
    OSPFV3 = "OSPFv3"
    BGP = "BGP"
    LDP = "LDP"
    RSVP = "RSVP"
    PIM = "PIM"
    DVMRP = "DVMRP"
    IGMP = "IGMP"
    VRRP = "VRRP"
    SRRP = "SRRP"
    BFD = "BFD"


class InterfaceProtocol(StrEnum):
    """L2 interface protocols (per interface enabled_protocols).

    Attributes:
        LACP: Link Aggregation Control Protocol
        LLDP: Link Layer Discovery Protocol
        CDP: Cisco Discovery Protocol
        UDLD: Unique Identification Link Detection Protocol
        CTP: CTP
        GVRP: GARP VLAN Registration Protocol
        VTP: VLAN Trunking Protocol
        STP: Spanning Tree Protocol
        BFD: Bidirectional Forwarding Detection
        OAM: OAM
        NDP: Neighbor Discovery Protocol
        DRY_NO: DRY cable pair, no signal
        DRY_NC: DRY cable pair, open (not connected)
        DRY_PULSE: DRY cable pair, pulse present
    """

    LACP = "LACP"
    LLDP = "LLDP"
    CDP = "CDP"
    UDLD = "UDLD"
    CTP = "CTP"
    GVRP = "GVRP"
    VTP = "VTP"
    STP = "STP"
    BFD = "BFD"
    OAM = "OAM"
    NDP = "NDP"
    DRY_NO = "DRY_NO"
    DRY_NC = "DRY_NC"
    DRY_PULSE = "DRY_PULSE"


class Afi(StrEnum):
    """Address families (enabled_afi).

    Attributes:
        IPV4: IPv4 unicast
        IPV6: IPv6 unicast
        ISO: IS-IS (CLNS)
        MPLS: MPLS (LDP labels)
        BRIDGE: bridging
        ES: EVPN Ethernet Segment
        ATM: ATM
        ISCSI: iSCSI
    """

    IPV4 = "IPv4"
    IPV6 = "IPv6"
    ISO = "ISO"
    MPLS = "MPLS"
    BRIDGE = "BRIDGE"
    ES = "ES"
    ATM = "ATM"
    ISCSI = "iSCSI"


class VlanRewriteOp(StrEnum):
    """QinQ VLAN rewrite operations.

    Attributes:
        POP: pop outer VLAN
        PUSH: push outer VLAN
        SWAP: swap outer and inner VLAN
        DROP: drop outer VLAN
    """

    POP = "pop"
    PUSH = "push"
    SWAP = "swap"
    DROP = "drop"


class DynamicVlanService(StrEnum):
    """Dynamic (GVRP/MVR) VLAN services.

    Attributes:
        VOICE: voice VLAN
        MVR: Multi-VLAN Registration
    """

    VOICE = "voice"
    MVR = "mvr"


class TunnelType(StrEnum):
    """Tunnel encapsulation types.

    Attributes:
        GRE: Generic Routing Encapsulation
        IPIP: IP-in-IP
        IPSEC: IPsec
        PPTP: Point-to-Point Tunneling Protocol
        L2TP: Layer 2 Tunneling Protocol
        PPPOE: PPP over Ethernet
        PPP: Point-to-Point Protocol
        SSTP: Secure Socket Tunneling Protocol
        EOIP: Ethernet over IP
        SLIP: Serial Line Internet Protocol
        OVPN: OpenVPN
        WG: WireGuard
        OTHER: other
    """

    GRE = "GRE"
    IPIP = "IPIP"
    IPSEC = "IPsec"
    PPTP = "PPTP"
    L2TP = "L2TP"
    PPPOE = "PPPOE"
    PPP = "PPP"
    SSTP = "SSTP"
    EOIP = "EOIP"
    SLIP = "SLIP"
    OVPN = "OVPN"
    WG = "WG"
    OTHER = "other"


class InterfaceType(StrEnum):
    """Interface types.

    Attributes:
        PHYSICAL: physical port
        SVI: switched virtual interface
        AGGREGATED: aggregated (port channel) interface
        LOOPBACK: loopback
        MANAGEMENT: management
        NULL: null
        TUNNEL: tunnel
        OTHER: other
        TEMPLATE: template
        DRY: DRY (digital radio) interface
        INTERNAL: internal
        UNKNOWN: unknown
        VIRTUAL: virtual
    """

    PHYSICAL = "physical"
    SVI = "SVI"
    AGGREGATED = "aggregated"
    LOOPBACK = "loopback"
    MANAGEMENT = "management"
    NULL = "null"
    TUNNEL = "tunnel"
    OTHER = "other"
    TEMPLATE = "template"
    DRY = "dry"
    INTERNAL = "internal"
    UNKNOWN = "unknown"
    VIRTUAL = "virtual"


class VpnType(StrEnum):
    """Forwarding instance (VPN) types.

    Attributes:
        TABLE: global IP table (default VRF)
        BRIDGE: bridging domain (BD)
        VRF: L3 VPN (VRF instance)
        VLL: virtual leased line (EVPL)
        VPLS: virtual private LAN service
        EVPN: Ethernet VPN
        VXLAN: VXLAN segment
    """

    TABLE = "table"
    BRIDGE = "bridge"
    VRF = "vrf"
    VLL = "vll"
    VPLS = "vpls"
    EVPN = "evpn"
    VXLAN = "vxlan"


class GetInterfacesInterfacesItemInputVlanMapRewrite(TypedDict, total=False):
    """QinQ input VLAN rewrite rule.

    Attributes:
        op: rewrite operation (VlanRewriteOp)
        vlan: VLAN ID for push/swap operations
    """

    op: Required[VlanRewriteOp]
    vlan: NotRequired[VLANID]


class GetInterfacesInterfacesItemInputVlanMap(TypedDict, total=False):
    """QinQ input VLAN mapping (service VLAN to customer VLANs).

    Attributes:
        stack: QinQ stack level (0-2)
        outer_vlans: list of service (outer) VLANs
        inner_vlans: list of customer (inner) VLANs
        rewrite: list of rewrite rules
    """

    stack: Required[Annotated[Annotated[int, Ge(0), Le(2)], defaults(stack=0)]]
    outer_vlans: NotRequired[list[VLANID]]
    inner_vlans: NotRequired[list[VLANID]]
    rewrite: NotRequired[list[GetInterfacesInterfacesItemInputVlanMapRewrite]]


class GetInterfacesInterfacesItemOutputVlanMapRewrite(TypedDict, total=False):
    """QinQ output VLAN rewrite rule.

    Attributes:
        op: rewrite operation (VlanRewriteOp)
        vlan: VLAN ID for push/swap operations
    """

    op: Required[VlanRewriteOp]
    vlan: NotRequired[VLANID]


class GetInterfacesInterfacesItemOutputVlanMap(TypedDict, total=False):
    """QinQ output VLAN mapping (customer VLANs to service VLANs).

    Attributes:
        stack: QinQ stack level (0-2)
        outer_vlans: list of service (outer) VLANs
        inner_vlans: list of customer (inner) VLANs
        rewrite: list of rewrite rules
    """

    stack: Required[Annotated[Annotated[int, Ge(0), Le(2)], defaults(stack=0)]]
    outer_vlans: NotRequired[list[VLANID]]
    inner_vlans: NotRequired[list[VLANID]]
    rewrite: NotRequired[list[GetInterfacesInterfacesItemOutputVlanMapRewrite]]


class GetInterfacesInterfacesItemDynamicVlans(TypedDict):
    """Dynamic VLAN assignment (GVRP/MVR).

    Attributes:
        vlan: VLAN ID
        service: service type (DynamicVlanService)
    """

    vlan: Required[VLANID]
    service: Required[DynamicVlanService]


class GetInterfacesInterfacesItemTunnel(TypedDict, total=False):
    """Tunnel parameters for tunnel interfaces.

    Attributes:
        type: tunnel encapsulation (TunnelType)
        local_address: tunnel source IP
        remote_address: tunnel destination IP
    """

    type: Required[TunnelType]
    local_address: NotRequired[IP]
    remote_address: NotRequired[IP]


class GetInterfacesInterfacesItem(TypedDict, total=False):
    """Logical interface (L3 subinterface).

    Attributes:
        name: interface name
        admin_status: administratively enabled
        oper_status: operationally enabled
        mtu: MTU in bytes
        description: interface description
        mac: interface MAC address
        vlan_ids: VLANs carried on the interface (QinQ stacks)
        enabled_afi: enabled address families (Afi)
        ipv4_addresses: assigned IPv4 prefixes
        ipv6_addresses: assigned IPv6 prefixes
        iso_addresses: assigned CLNS (ISO) addresses
        vpi: ATM VPI
        vci: ATM VCI
        enabled_protocols: enabled L3 routing protocols (RoutingProtocol)
        untagged_vlan: PVID (untagged) VLAN
        tagged_vlans: allowed VLANs on trunk
        input_vlan_map: QinQ input VLAN mappings
        output_vlan_map: QinQ output VLAN mappings
        dynamic_vlans: dynamic (GVRP/MVR) VLAN assignments
        ip_unnumbered_subinterface: L3 unnumbered reference to another interface
        snmp_ifindex: SNMP ifIndex
        tunnel: tunnel parameters for tunnel interfaces
    """

    name: Required[IfName]
    admin_status: Required[Annotated[bool, defaults(admin_status=False)]]
    oper_status: Required[Annotated[bool, defaults(oper_status=False)]]
    mtu: NotRequired[int]
    description: NotRequired[str]
    mac: NotRequired[MAC]
    vlan_ids: NotRequired[Annotated[list[int], VLANStack()]]
    enabled_afi: NotRequired[list[Afi]]
    ipv4_addresses: NotRequired[list[IPv4Prefix]]
    ipv6_addresses: NotRequired[list[IPv6Prefix]]
    iso_addresses: NotRequired[list[str]]
    vpi: NotRequired[int]
    vci: NotRequired[int]
    enabled_protocols: NotRequired[list[RoutingProtocol]]
    untagged_vlan: NotRequired[VLANID]
    tagged_vlans: NotRequired[list[VLANID]]
    input_vlan_map: NotRequired[list[GetInterfacesInterfacesItemInputVlanMap]]
    output_vlan_map: NotRequired[list[GetInterfacesInterfacesItemOutputVlanMap]]
    dynamic_vlans: NotRequired[list[GetInterfacesInterfacesItemDynamicVlans]]
    ip_unnumbered_subinterface: NotRequired[IfName]
    snmp_ifindex: NotRequired[int]
    tunnel: NotRequired[GetInterfacesInterfacesItemTunnel]


class GetInterfacesInterfaces(TypedDict, total=False):
    """Physical interface.

    Attributes:
        name: interface name as reported by the device
        default_name: normalized interface name (canonical naming)
        type: interface type (InterfaceType)
        admin_status: administratively enabled
        oper_status: operationally enabled
        aggregated_interface: aggregation group name for member ports
        enabled_protocols: enabled L2 protocols (InterfaceProtocol)
        description: interface description
        mac: interface MAC address
        snmp_ifindex: SNMP ifIndex
        hints: labeling hints (topology direction, role, port group, technology)
        caps: capability data
        subinterfaces: list of logical (L3) interfaces
    """

    name: Required[IfName]
    default_name: NotRequired[str]
    type: Required[InterfaceType]
    admin_status: Required[Annotated[bool, defaults(admin_status=False)]]
    oper_status: Required[Annotated[bool, defaults(oper_status=False)]]
    aggregated_interface: NotRequired[IfName]
    enabled_protocols: NotRequired[list[InterfaceProtocol]]
    description: NotRequired[str]
    mac: NotRequired[MAC]
    snmp_ifindex: NotRequired[int]
    hints: NotRequired[
        Annotated[
            list[str],
            Labels(
                default_scope="noc::interface::hints",
                scopes=[
                    "noc::topology::direction",
                    "noc::interface::role",
                    "noc::interface::hints",
                    "noc::interface::port_group",
                    "technology::pon",
                    "technology::ethernet",
                    "technology::dsl",
                    "technology::radio",
                ],
            ),
        ]
    ]
    caps: NotRequired[dict[str, Any]]
    subinterfaces: Required[list[GetInterfacesInterfacesItem]]


class GetInterfaces(TypedDict, total=False):
    """Script result: interface table for a forwarding instance.

    Attributes:
        forwarding_instance: VRF/BD name ("default" for global table)
        virtual_router: virtual router name (MPLS VPN)
        type: forwarding instance type (VpnType)
        rd: Route Distinguisher
        rt_export: export Route Targets
        rt_import: import Route Targets
        vpn_id: VPN instance ID
        interfaces: list of physical interfaces
    """

    forwarding_instance: Required[Annotated[str, defaults(forwarding_instance="default")]]
    virtual_router: NotRequired[str]
    type: Required[
        Annotated[
            Annotated[
                VpnType, Aliases(**{"ip": "table", "VRF": "vrf", "VPLS": "vpls", "VLL": "vll"})
            ],
            defaults(type="table"),
        ]
    ]
    rd: NotRequired[RD]
    rt_export: NotRequired[list[RD]]
    rt_import: NotRequired[list[RD]]
    vpn_id: NotRequired[str]
    interfaces: Required[list[GetInterfacesInterfaces]]


class IGetInterfaces(BaseInterface):
    """
    IGetInterfaces.

    Common usage scenarios

    L3 IPv4/IPv6 port.
    ------------------
    forwarding_instance:
        forwarding_instance = "default"
        type = "ip"
        interfaces:
            name = physical port name
            type = "physical"
            mac = interface mac address
            subinterfaces:
                name = interface name (same as physical name for most platforms)
                enabled_afi = ["IPv4", "IPv6"]
                ipv4_addresses = list of IPv4 addresses
                ipv6_addresses = list of IPv6 addresses

    L3 IP Unnumbered IPv4
    ---------------------
    forwarding_instance:
        forwarding_instance = "default"
        type = "ip"
        interfaces:
            name = physical port name
            type = "physical"
            mac = interface mac address
            subinterfaces:
                name = interface name (same as physical name for most platforms)
                enabled_afi = ["IPv4"]
                ip_unnumbered_subinterface = subinterface name to borrow an address

    L2 Switchport (untagged access port in VLANID)
    ----------------------------------------------
    forwarding_instance:
        forwarding_instance = "default"
        type = "ip"
        interfaces:
            name = physical port name
            type = "physical"
            mac = interface mac address
            subinterfaces:
                name = interface name (same as physical name for most platforms)
                enabled_afi = ["BRIDGE"]
                untagged_vlan = VLANID

    L2 Switchport (tagged port in VLANS)
    ----------------------------------------------
    forwarding_instance:
        forwarding_instance = "default"
        type = "ip"
        interfaces:
            name = physical port name
            type = "physical"
            mac = interface mac address
            subinterfaces:
                name = interface name (same as physical name for most platforms)
                enabled_afi = ["BRIDGE"]
                tagged_vlans = VLANS (list)

    L2 Ethernet Services (VLAN Mappings)
    ------------------------------------
    forwarding_instance:
        forwarding_instance = "default"
        type = "ip"
        interfaces:
            name = physical port name
            type = "physical"
            mac = interface mac address
            subinterfaces:
                name = interface name (same as physical name for most platforms)
                enabled_afi = ["ES"]
                input_vlan_map = [{
                    stack: 0 | 1 | 2  # Untagged | 802.1Q | Q-in-Q
                    macs: [...mac addresses list...]
                    inner_vlans: [...vlans list...]
                    outer_vlans: [...vlans list...]
                    rewrite: [
                        {
                            op: "pop" | "push" | "swap",
                            vlan: vlan id
                        },
                        ...
                    ]
                }]
                output_vlan_map = ... like input_vlan_map ...

    * Untagged port in vlan 100
    input_vlan_map = [{
        stack: 0,
        rewrite: [{
            op: "push",
            vlan: 100
        }]
    }]
    output_vlan_map = [{
        stack: 1,
        inner_vlans: [100]
        rewrite: [{
            op: "pop"
        }]
    }]
    * Tagged vlans 100-200, untagged vlan 5
    input_vlan_map = [
        {
            stack: 0,
            rewrite: [{
                op: "push",
                vlan: 5
            }]
        },
        {
            stack: 1,
            inner_vlans: [100, .., 200]
        }
    ]
    output_vlan_map = [
        {
            stack: 1,
            inner_vlans: [5],
            rewrite: [{
                op: "pop"
            }]
        },
        {
            stack: 1,
            inner_vlans: [100, .., 200]
        }
    ]
    * Tagged 100-200, push outer vlan 10
    input_vlan_map = [{
        stack: 1,
        inner_vlans: [100, .., 200],
        rewrite: [{
            op: "push",
            vlan: 10
        }]
    }]
    output_vlan_map = [{
        stack: 2,
        outer_vlans: [10],
        inner_vlans: [100, .., 200],
        rewrite: [{
            op: "pop"
        }]
    }]

    L3-terminated 802.1Q trunk (in VLAN1 and VLAN2)
    -----------------------------------------------
    forwarding_instance:
        forwarding_instance = "default"
        type = "ip"
        interfaces:
            name = physical port name
            type = "physical"
            mac = interface mac address
            subinterfaces:
                name = interface name.VLAN1 (for most platforms)
                vlan_ids = [VLAN1]
                enabled_afi = ["IPv4"]
                ipv4_addresses = [list of VLAN1 addresses]

                name = interface name.VLAN2 (for most platforms)
                vlan_ids = [VLAN2]
                enabled_afi = ["IPv4"]
                ipv4_addresses = [list of VLAN2 addresses]

    L3 portchannel (if1 is aggregated interface of if2 and if3 with LACP)
    -----------------------------------------------------------
    forwarding_instance:
        forwarding_instance = "default"
        type = "ip"
        interfaces:
            name = if1
            type = "aggregated"
            subinterfaces:
                name = interface name (same as parent for most platforms)
                enabled_afi = ["IPv4"]
                ipv4_addresses = list of IPv4 addresses

            name = if2
            type = "physical"
            enabled_protoocols = ["LACP"]
            aggregated_interface = "if1"

            name = if3
            type = "physical"
            enabled_protoocols = ["LACP"]
            aggregated_interface = "if1"

    L2 portchannel, tagged (if1 is aggregated interface of if2(LACP) and if3(static))
    ---------------------------------------------------------------------------------
    forwarding_instance:
        forwarding_instance = "default"
        type = "ip"
        interfaces:
            name = if1
            type = "aggregated"
            subinterfaces:
                name = interface name (same as parent for most platforms)
                enabled_afi = ["BRIDGE"]
                tagged_vlans = list of tagged vlans

            name = if2
            type = "physical"
            enabled_protocols = ["LACP"]
            aggregated_interface = "if1"

            name = if3
            type = "physical"
            aggregated_interface = "if1"

    802.1Q trunk. (VLAN1 is L3, VLAN2 in VRF1)
    -----------------------------------------
    forwarding_instance:
        forwarding_instance = "default"
        type = "ip"
        interfaces:
            name = interface name
            type = "physical"
            subinterfaces:
                name = interface name.VLAN1 (for most platforms)
                vlan_ids = [VLAN1]
                enabled_afi = ["IPv4"]
                ipv4_addresses = List of VLAN1 addresses

        forwarding_instance = "VRF1"
        type = "vrf"
        @todo RD
        interfaces:
            name = interface name
            type = "physical"
            subinterfaces:
                name = interface name.VLAN2 (for most platforms)
                vlan_ids = [VLAN2]
                enabled_afi = ["IPv4"]
                ipv4_addresses = List of VLAN2 addresses in VRF1

    DSLAM routed port
    -----------------
    forwarding_instance:
    forwarding_instance = "default"
    type = "ip"
    interfaces:
        name = physical port name
        type = "physical"
        subinterfaces:
            name = interface name (same as physical name for most platforms)
            enabled_afi = ["IPv4", "IPv6", "ATM"]
            ipv4_addresses = list of IPv4 addresses
            ipv6_addresses = list of IPv6 addresses
            vpi = port vpi
            vci = port vci

    DSLAM bridge port
    -----------------
    forwarding_instance:
    forwarding_instance = "default"
    type = "ip"
    interfaces:
        name = physical port name
        type = "physical"
        subinterfaces:
            name = interface name (same as physical name for most platforms)
            enabled_afi = ["BRIDGE", "ATM"]
            untagged_vlan = untagged vlan, if any
            tagged_vlans = list of tagged vlans, if any
            vpi = port vpi
            vci = port vci

    """

    returns = list[GetInterfaces]


class BaseGetInterfaces[Q: BaseProfile = BaseProfile](BaseScript[list[GetInterfaces], Q]):
    """Get interface table: forwarding instances with physical interfaces
    and their L3 subinterfaces.

    Result is a list of forwarding instances (VRF/BD/global table),
    each containing physical interfaces with subinterfaces.
    Discovery syncs the Interface/SubInterface CMDB, VLANs, VPN
    instances and interface labels from the result.
    """

    def execute(self, **kwargs: Any) -> list[GetInterfaces] | None:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetInterfaces] | None:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> list[GetInterfaces] | None:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetInterfaces
