# ----------------------------------------------------------------------
# ScriptsProto protocol
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from collections.abc import Iterator
from typing import Any, Protocol

# NOC modules
from noc.core.adapters.icommands import Commands
from noc.core.adapters.idiagnosticheck import DiagnosticCheck
from noc.core.adapters.igetarp import GetARPItem
from noc.core.adapters.igetbeef import GetBeef
from noc.core.adapters.igetbfdsessions import GetBFDSessions
from noc.core.adapters.igetbgppeerstatus import GetBGPPeerStatus
from noc.core.adapters.igetcdpneighbors import GetCDPNeighbors
from noc.core.adapters.igetchassisid import GetChassisID
from noc.core.adapters.igetconfig import GetConfigItem
from noc.core.adapters.igetcoppertdrdiag import GetCopperTDRDiagItem
from noc.core.adapters.igetcpe import GetCPE
from noc.core.adapters.igetcpestatus import GetCPEStatus
from noc.core.adapters.igetdhcpbinding import GetDHCPBindingItem
from noc.core.adapters.igetdiscoveryid import GetDiscoveryID
from noc.core.adapters.igetdomstatus import GetDOMStatusItem
from noc.core.adapters.igetdot11associations import GetDot11AssociationsItem
from noc.core.adapters.igetfdpneighbors import GetFDPNeighbors
from noc.core.adapters.igethuaweindpneighbors import GetHuaweiNDPNeighbors
from noc.core.adapters.igetinterfaceproperties import GetInterfaceProperties
from noc.core.adapters.igetinterfaces import GetInterfaces
from noc.core.adapters.igetinterfacestatus import GetInterfaceStatusItem
from noc.core.adapters.igetinterfacestatusex import GetInterfaceStatusEx
from noc.core.adapters.igetinventory import GetInventory
from noc.core.adapters.igetipdiscovery import GetIPDiscoveryItem
from noc.core.adapters.igetipv6neighbor import GetIPv6NeighborItem
from noc.core.adapters.igetlacpneighbors import GetLACPNeighbors
from noc.core.adapters.igetlldpneighbors import GetLLDPNeighbors
from noc.core.adapters.igetlocalusers import GetLocalUsersItem
from noc.core.adapters.igetmacaddresstable import GetMACAddressTableItem
from noc.core.adapters.igetmetrics import GetMetrics
from noc.core.adapters.igetmplsvpn import GetMPLSVPNItem
from noc.core.adapters.igetntpstatus import GetNTPStatus
from noc.core.adapters.igetoamstatus import GetOAMStatusItem
from noc.core.adapters.igetportchannel import GetPortchannelItem
from noc.core.adapters.igetreptopology import GetREPTopology
from noc.core.adapters.igetresolverconfig import GetResolverConfig
from noc.core.adapters.igetslaprobes import GetSLAProbes
from noc.core.adapters.igetspanningtree import GetSpanningTree
from noc.core.adapters.igetswitchport import GetSwitchportItem
from noc.core.adapters.igettechsupport import GetTechSupportItem
from noc.core.adapters.igetudldneighbors import GetUDLDNeighbors
from noc.core.adapters.igetversion import GetVersion
from noc.core.adapters.igetvlans import GetVlansItem
from noc.core.adapters.ilogin import Login
from noc.core.adapters.iping import Ping
from noc.core.adapters.isetswitchport import SetSwitchport
from noc.core.adapters.isyncprefixlists import SyncPrefixListsItem
from noc.core.adapters.isyncvlans import SyncVlans
from noc.core.adapters.types import OID


class ScriptsProto(Protocol):
    """
    Static contract for the ManagedObject.scripts hub.

    Each method corresponds to a script name exposed by the
    scripts hub. The return type is taken from the script base
    class contract (BaseScript[T, P]).

    Scripts accept profile-specific input parameters. Parameters
    are not typed yet and are passed through **kwargs.
    """

    def __contains__(self, name: str) -> bool: ...
    def __getitem__(self, name: str) -> Any: ...
    def __iter__(self) -> Iterator[str]: ...

    def add_vlan(self, /, *, streaming: bool | None = None, **kwargs: Any) -> bool: ...
    def commands(self, /, *, streaming: bool | None = None, **kwargs: Any) -> Commands: ...
    def configure(self, /, *, streaming: bool | None = None, **kwargs: Any) -> Commands: ...
    def get_arp(self, /, *, streaming: bool | None = None, **kwargs: Any) -> list[GetARPItem]: ...
    def get_beef(self, /, *, streaming: bool | None = None, **kwargs: Any) -> GetBeef: ...
    def get_bfd_sessions(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetBFDSessions]: ...
    def get_bgp_peer_status(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetBGPPeerStatus]: ...
    def get_capabilities(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> dict[str, Any]: ...
    def get_cdp_neighbors(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> GetCDPNeighbors: ...
    def get_chassis_id(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetChassisID]: ...
    def get_config(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetConfigItem] | str: ...
    def get_copper_tdr_diag(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetCopperTDRDiagItem]: ...
    def get_cpe(self, /, *, streaming: bool | None = None, **kwargs: Any) -> list[GetCPE]: ...
    def get_cpe_status(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetCPEStatus]: ...
    def get_dhcp_binding(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetDHCPBindingItem]: ...
    def get_discovery_id(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> GetDiscoveryID: ...
    def get_dom_status(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetDOMStatusItem]: ...
    def get_dot11_associations(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetDot11AssociationsItem]: ...
    def get_fdp_neighbors(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> GetFDPNeighbors: ...
    def get_fqdn(self, /, *, streaming: bool | None = None, **kwargs: Any) -> str: ...
    def get_huawei_ndp_neighbors(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetHuaweiNDPNeighbors]: ...
    def get_ifindexes(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> dict[str, Any]: ...
    def get_interface_index(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> int | None: ...
    def get_interface_properties(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetInterfaceProperties]: ...
    def get_interface_status(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetInterfaceStatusItem]: ...
    def get_interface_status_ex(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetInterfaceStatusEx]: ...
    def get_interfaces(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetInterfaces]: ...
    def get_inventory(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetInventory]: ...
    def get_ip_discovery(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetIPDiscoveryItem]: ...
    def get_ipv6_neighbor(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetIPv6NeighborItem]: ...
    def get_lacp_neighbors(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetLACPNeighbors]: ...
    def get_license(self, /, *, streaming: bool | None = None, **kwargs: Any) -> dict[str, Any]: ...
    def get_lldp_neighbors(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetLLDPNeighbors]: ...
    def get_local_users(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetLocalUsersItem]: ...
    def get_mac_address_table(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]: ...
    def get_metrics(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetMetrics]: ...
    def get_mpls_vpn(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetMPLSVPNItem]: ...
    def get_ntp_status(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetNTPStatus]: ...
    def get_oam_status(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetOAMStatusItem]: ...
    def get_params(self, /, *, streaming: bool | None = None, **kwargs: Any) -> dict[str, Any]: ...
    def get_portchannel(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetPortchannelItem]: ...
    def get_rep_topology(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetREPTopology]: ...
    def get_resolver_config(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> GetResolverConfig: ...
    def get_sla_probes(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetSLAProbes]: ...
    def get_snmp_get(self, /, *, streaming: bool | None = None, **kwargs: Any) -> str | None: ...
    def get_snmp_getnext(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[tuple[OID, str]] | None: ...
    def get_spanning_tree(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> GetSpanningTree: ...
    def get_switch(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetConfigItem] | str: ...
    def get_switchport(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetSwitchportItem]: ...
    def get_system(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetConfigItem] | str: ...
    def get_tech_support(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetTechSupportItem] | str: ...
    def get_udld_neighbors(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetUDLDNeighbors]: ...
    def get_uptime(self, /, *, streaming: bool | None = None, **kwargs: Any) -> float | None: ...
    def get_version(self, /, *, streaming: bool | None = None, **kwargs: Any) -> GetVersion: ...
    def get_vlans(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[GetVlansItem]: ...
    def has_vlan(self, /, *, streaming: bool | None = None, **kwargs: Any) -> bool: ...
    def login(self, /, *, streaming: bool | None = None, **kwargs: Any) -> Login: ...
    def ping(self, /, *, streaming: bool | None = None, **kwargs: Any) -> Ping: ...
    def reboot(self, /, *, streaming: bool | None = None, **kwargs: Any) -> dict[str, Any]: ...
    def remove_vlan(self, /, *, streaming: bool | None = None, **kwargs: Any) -> bool: ...
    def run_checks(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[DiagnosticCheck]: ...
    def set_param(self, /, *, streaming: bool | None = None, **kwargs: Any) -> dict[str, Any]: ...
    def set_switchport(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> SetSwitchport: ...
    def sync_prefix_lists(
        self, /, *, streaming: bool | None = None, **kwargs: Any
    ) -> list[SyncPrefixListsItem]: ...
    def sync_vlans(self, /, *, streaming: bool | None = None, **kwargs: Any) -> SyncVlans: ...
