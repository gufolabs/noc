# ---------------------------------------------------------------------
# IGetSpanningTree
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IfName, VLANIDMap


class StpPortState(StrEnum):
    """STP port states.

    Attributes:
        DISABLED: port is disabled
        DISCARDING: discarding (RSTP, not passing BPDUs/data)
        LEARNING: learning (learning MACs, not forwarding)
        FORWARDING: forwarding
        BROKEN: STP broken (no BPDUs received)
        LISTEN: listening (legacy STP)
        UNKNOWN: unknown
        LOOPBACK: loopback detected
        BLOCKING: blocking (legacy STP)
    """

    DISABLED = "disabled"
    DISCARDING = "discarding"
    LEARNING = "learning"
    FORWARDING = "forwarding"
    BROKEN = "broken"
    LISTEN = "listen"
    UNKNOWN = "unknown"
    LOOPBACK = "loopback"
    BLOCKING = "blocking"


class StpPortRole(StrEnum):
    """STP port roles.

    Attributes:
        DISABLED: port is disabled
        ALTERNATE: alternate port (backup root path)
        BACKUP: backup port (backup designated path)
        ROOT: root port (best path to the root bridge)
        DESIGNATED: designated port
        MASTER: master port (MSTP, best path to the CIST root)
        NONSTP: port is outside spanning tree (e.g. trunk)
        UNKNOWN: unknown
    """

    DISABLED = "disabled"
    ALTERNATE = "alternate"
    BACKUP = "backup"
    ROOT = "root"
    DESIGNATED = "designated"
    MASTER = "master"
    NONSTP = "nonstp"
    UNKNOWN = "unknown"


class StpMode(StrEnum):
    """Spanning tree modes.

    Attributes:
        NONE: spanning tree is disabled
        STP: IEEE 802.1D
        RSTP: IEEE 802.1w (rapid)
        MSTP: IEEE 802.1s (multiple)
        PVST: Per-VLAN Spanning Tree
        RAPID_PVST: Rapid Per-VLAN Spanning Tree
    """

    NONE = "None"
    STP = "STP"
    RSTP = "RSTP"
    MSTP = "MSTP"
    PVST = "PVST+"
    RAPID_PVST = "rapid-PVST+"


class GetSpanningTreeConfigurationMstp(TypedDict):
    """MSTP region configuration.

    Attributes:
        region: MSTP region name
        revision: configuration revision
    """

    region: Required[str]
    revision: Required[int]


class GetSpanningTreeConfiguration(TypedDict, total=False):
    """Spanning tree configuration.

    Attributes:
        MSTP: MSTP region configuration
    """

    MSTP: NotRequired[GetSpanningTreeConfigurationMstp]


class GetSpanningTreeItemItem(TypedDict):
    """STP port (interface) state in an STP instance.

    Attributes:
        interface: interface name
        port_id: STP port ID
        state: port state (StpPortState)
        role: port role (StpPortRole)
        priority: port path cost/priority
        designated_bridge_id: designated bridge ID
        designated_bridge_priority: designated bridge priority
        designated_port_id: designated port ID
        point_to_point: point-to-point link type
        edge: edge port (PortFast)
    """

    interface: Required[IfName]
    port_id: Required[str]
    state: Required[StpPortState]
    role: Required[StpPortRole]
    priority: Required[int]
    designated_bridge_id: Required[MAC]
    designated_bridge_priority: Required[int]
    designated_port_id: Required[str]
    point_to_point: Required[bool]
    edge: Required[bool]


class GetSpanningTreeItem(TypedDict):
    """STP instance (per VLAN group).

    Attributes:
        id: instance ID (VLAN ID for PVST)
        vlans: VLANs in the instance
        root_id: root bridge MAC address
        root_priority: root path cost
        bridge_id: local bridge MAC address
        bridge_priority: local bridge priority
        interfaces: per-port states
    """

    id: Required[int]
    vlans: Required[VLANIDMap]
    root_id: Required[MAC]
    root_priority: Required[int]
    bridge_id: Required[MAC]
    bridge_priority: Required[int]
    interfaces: Required[list[GetSpanningTreeItemItem]]


class GetSpanningTree(TypedDict, total=False):
    """Script result: spanning tree configuration and state.

    Attributes:
        mode: spanning tree mode (StpMode)
        configuration: spanning tree configuration
        instances: list of STP instances
    """

    mode: Required[StpMode]
    configuration: NotRequired[GetSpanningTreeConfiguration]
    instances: Required[list[GetSpanningTreeItem]]


class IGetSpanningTree(BaseInterface):
    """Spanning tree state."""

    returns = GetSpanningTree


class BaseGetSpanningTree[Q: BaseProfile = BaseProfile](BaseScript[GetSpanningTree, Q]):
    """Get spanning tree (STP/RSTP/MSTP) configuration and state.

    Result contains the STP mode, configuration and per-instance
    port states/roles.
    """

    def execute(self, **kwargs: Any) -> GetSpanningTree | None:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> GetSpanningTree | None:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> GetSpanningTree | None:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetSpanningTree
