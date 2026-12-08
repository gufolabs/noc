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
from noc.core.adapters.commands import Commands
from noc.core.adapters.get_alarms import GetAlarms
from noc.core.adapters.get_arp import GetARPItem
from noc.core.adapters.get_beef import GetBeef
from noc.core.adapters.get_bfd_sessions import GetBFDSessions
from noc.core.adapters.get_bgp_peer_status import GetBGPPeerStatus
from noc.core.adapters.get_cdp_neighbors import GetCDPNeighbors
from noc.core.adapters.get_chassis_id import GetChassisID
from noc.core.adapters.get_config import GetConfigItem
from noc.core.adapters.get_copper_tdr_diag import GetCopperTDRDiagItem
from noc.core.adapters.get_cpe import GetCPE
from noc.core.adapters.get_cpe_status import GetCPEStatus
from noc.core.adapters.get_dhcp_binding import GetDHCPBindingItem
from noc.core.adapters.get_discovery_id import GetDiscoveryID
from noc.core.adapters.get_dom_status import GetDOMStatusItem
from noc.core.adapters.get_dot11_associations import GetDot11AssociationsItem
from noc.core.adapters.get_fdp_neighbors import GetFDPNeighbors
from noc.core.adapters.get_huawei_ndp_neighbors import GetHuaweiNDPNeighbors
from noc.core.adapters.get_interface_properties import GetInterfaceProperties
from noc.core.adapters.get_interface_status import GetInterfaceStatusItem
from noc.core.adapters.get_interface_status_ex import GetInterfaceStatusEx
from noc.core.adapters.get_interfaces import GetInterfaces
from noc.core.adapters.get_inventory import GetInventory
from noc.core.adapters.get_ip_discovery import GetIPDiscoveryItem
from noc.core.adapters.get_ipv6_neighbor import GetIPv6NeighborItem
from noc.core.adapters.get_lacp_neighbors import GetLACPNeighbors
from noc.core.adapters.get_lldp_neighbors import GetLLDPNeighbors
from noc.core.adapters.get_local_users import GetLocalUsersItem
from noc.core.adapters.get_mac_address_table import GetMACAddressTableItem
from noc.core.adapters.get_metrics import GetMetrics
from noc.core.adapters.get_mpls_vpn import GetMPLSVPNItem
from noc.core.adapters.get_ntp_status import GetNTPStatus
from noc.core.adapters.get_oam_status import GetOAMStatusItem
from noc.core.adapters.get_portchannel import GetPortchannelItem
from noc.core.adapters.get_rep_topology import GetREPTopology
from noc.core.adapters.get_resolver_config import GetResolverConfig
from noc.core.adapters.get_sla_probes import GetSLAProbes
from noc.core.adapters.get_spanning_tree import GetSpanningTree
from noc.core.adapters.get_switchport import GetSwitchportItem
from noc.core.adapters.get_tech_support import GetTechSupportItem
from noc.core.adapters.get_udld_neighbors import GetUDLDNeighbors
from noc.core.adapters.get_version import GetVersion
from noc.core.adapters.get_vlans import GetVlansItem
from noc.core.adapters.login import Login
from noc.core.adapters.ping import Ping
from noc.core.adapters.run_checks import DiagnosticCheck
from noc.core.adapters.set_switchport import SetSwitchport
from noc.core.adapters.sync_prefix_lists import SyncPrefixListsItem
from noc.core.adapters.sync_vlans import SyncVlans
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
    def get_alarms(self, /) -> list[GetAlarms]: ...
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
