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
    scripts hub. The return type is taken from the script kind's
    contract (BaseScript[T, P]); the input parameters are taken
    from the kind's interface and use plain Python types.
    Parameters accepted by individual implementations but not
    declared by the interface are intentionally not exposed here.

    The "streaming" parameter is accepted only by get_metrics.
    """

    def __contains__(self, name: str) -> bool: ...
    def __getitem__(self, name: str) -> Any: ...
    def __iter__(self) -> Iterator[str]: ...

    def add_vlan(
        self, /, *, vlan_id: int, name: str, tagged_ports: list[str] | None = None
    ) -> bool: ...
    def commands(
        self,
        /,
        *,
        commands: list[str],
        ignore_cli_errors: bool | None = None,
        include_commands: bool | None = None,
        config_mode: bool | None = None,
        dry_run: bool | None = None,
    ) -> Commands: ...
    def configure(
        self,
        /,
        *,
        commands: list[str],
        ignore_cli_errors: bool | None = None,
        include_commands: bool | None = None,
        config_mode: bool | None = None,
        dry_run: bool | None = None,
    ) -> Commands: ...
    def get_arp(
        self, /, *, vrf: str | None = None, interface: str | None = None
    ) -> list[GetARPItem]: ...
    def get_beef(self, /, *, spec: dict[str, Any]) -> GetBeef: ...
    def get_bfd_sessions(self, /) -> list[GetBFDSessions]: ...
    def get_bgp_peer_status(
        self, /, *, peers: list[dict[str, Any]] | None = None
    ) -> list[GetBGPPeerStatus]: ...
    def get_capabilities(self, /, *, only: list[str] | None = None) -> dict[str, Any]: ...
    def get_cdp_neighbors(self, /) -> GetCDPNeighbors: ...
    def get_chassis_id(self, /) -> list[GetChassisID]: ...
    def get_config(self, /, *, policy: str | None = None) -> list[GetConfigItem] | str: ...
    def get_copper_tdr_diag(
        self, /, *, interface: str | None = None
    ) -> list[GetCopperTDRDiagItem]: ...
    def get_cpe(self, /) -> list[GetCPE]: ...
    def get_cpe_status(
        self, /, *, cpes: list[dict[str, Any]] | None = None
    ) -> list[GetCPEStatus]: ...
    def get_dhcp_binding(self, /) -> list[GetDHCPBindingItem]: ...
    def get_discovery_id(self, /) -> GetDiscoveryID: ...
    def get_dom_status(self, /, *, interface: str | None = None) -> list[GetDOMStatusItem]: ...
    def get_dot11_associations(self, /) -> list[GetDot11AssociationsItem]: ...
    def get_fdp_neighbors(self, /) -> GetFDPNeighbors: ...
    def get_fqdn(self, /) -> str: ...
    def get_huawei_ndp_neighbors(self, /) -> list[GetHuaweiNDPNeighbors]: ...
    def get_ifindexes(self, /) -> dict[str, Any]: ...
    def get_interface_index(self, /, *, interface: str) -> int | None: ...
    def get_interface_properties(
        self,
        /,
        *,
        interface: str | None = None,
        enable_ifindex: bool | None = None,
        enable_interface_mac: bool | None = None,
        enable_admin_status: bool | None = None,
        enable_oper_status: bool | None = None,
    ) -> list[GetInterfaceProperties]: ...
    def get_interface_status(
        self, /, *, interface: str | None = None
    ) -> list[GetInterfaceStatusItem]: ...
    def get_interface_status_ex(
        self, /, *, interfaces: list[dict[str, Any]] | None = None
    ) -> list[GetInterfaceStatusEx]: ...
    def get_interfaces(self, /) -> list[GetInterfaces]: ...
    def get_inventory(self, /) -> list[GetInventory]: ...
    def get_ip_discovery(self, /) -> list[GetIPDiscoveryItem]: ...
    def get_ipv6_neighbor(self, /, *, vrf: str | None = None) -> list[GetIPv6NeighborItem]: ...
    def get_lacp_neighbors(self, /) -> list[GetLACPNeighbors]: ...
    def get_license(self, /) -> dict[str, Any]: ...
    def get_lldp_neighbors(self, /) -> list[GetLLDPNeighbors]: ...
    def get_local_users(self, /) -> list[GetLocalUsersItem]: ...
    def get_mac_address_table(
        self,
        /,
        *,
        interface: str | None = None,
        vlan: int | None = None,
        mac: str | None = None,
    ) -> list[GetMACAddressTableItem]: ...
    def get_metrics(
        self,
        /,
        *,
        metrics: list[dict[str, Any]] | None = None,
        collected: list[dict[str, Any]] | None = None,
        streaming: bool | None = None,
    ) -> list[GetMetrics]: ...
    def get_mpls_vpn(self, /) -> list[GetMPLSVPNItem]: ...
    def get_ntp_status(self, /) -> list[GetNTPStatus]: ...
    def get_oam_status(self, /) -> list[GetOAMStatusItem]: ...
    def get_params(self, /) -> dict[str, Any]: ...
    def get_portchannel(self, /) -> list[GetPortchannelItem]: ...
    def get_rep_topology(self, /) -> list[GetREPTopology]: ...
    def get_resolver_config(self, /) -> GetResolverConfig: ...
    def get_sla_probes(self, /) -> list[GetSLAProbes]: ...
    def get_snmp_get(self, /, *, oid: str, community_suffix: str | None = None) -> str | None: ...
    def get_snmp_getnext(
        self,
        /,
        *,
        oid: str,
        community_suffix: str | None = None,
        bulk: bool | None = None,
        min_index: int | None = None,
        max_index: int | None = None,
    ) -> list[tuple[OID, str]] | None: ...
    def get_spanning_tree(self, /) -> GetSpanningTree: ...
    def get_switch(self, /, *, policy: str | None = None) -> list[GetConfigItem] | str: ...
    def get_switchport(self, /) -> list[GetSwitchportItem]: ...
    def get_system(self, /, *, policy: str | None = None) -> list[GetConfigItem] | str: ...
    def get_tech_support(self, /) -> list[GetTechSupportItem] | str: ...
    def get_udld_neighbors(self, /) -> list[GetUDLDNeighbors]: ...
    def get_uptime(self, /) -> float | None: ...
    def get_version(self, /) -> GetVersion: ...
    def get_vlans(self, /) -> list[GetVlansItem]: ...
    def has_vlan(self, /, *, vlan_id: int) -> bool: ...
    def login(self, /) -> Login: ...
    def ping(
        self,
        /,
        *,
        address: str,
        count: int | None = None,
        source_address: str | None = None,
        size: int | None = None,
        df: bool | None = None,
        vrf: str | None = None,
    ) -> Ping: ...
    def reboot(self, /, **kwargs: Any) -> None: ...
    def remove_vlan(self, /, *, vlan_id: int) -> bool: ...
    def run_checks(self, /, *, checks: list[dict[str, Any]]) -> list[DiagnosticCheck]: ...
    def set_param(self, /, **kwargs: Any) -> None: ...
    def set_switchport(
        self,
        /,
        *,
        configs: list[dict[str, Any]],
        protect_switchport: bool | None = None,
        protect_type: bool | None = None,
        debug: bool | None = None,
    ) -> SetSwitchport: ...
    def sync_prefix_lists(
        self, /, *, changed_prefix_lists: list[dict[str, Any]]
    ) -> list[SyncPrefixListsItem]: ...
    def sync_vlans(
        self,
        /,
        *,
        vlans: list[dict[str, Any]],
        tagged_ports: list[str] | None = None,
    ) -> SyncVlans: ...
