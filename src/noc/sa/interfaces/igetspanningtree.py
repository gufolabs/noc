# ---------------------------------------------------------------------
# IGetSpanningTree
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import MAC, IfName, VLANIDMap


class StpPortState(StrEnum):
    """STP port states"""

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
    """STP port roles"""

    DISABLED = "disabled"
    ALTERNATE = "alternate"
    BACKUP = "backup"
    ROOT = "root"
    DESIGNATED = "designated"
    MASTER = "master"
    NONSTP = "nonstp"
    UNKNOWN = "unknown"


class StpMode(StrEnum):
    """Spanning tree modes"""

    NONE = "None"
    STP = "STP"
    RSTP = "RSTP"
    MSTP = "MSTP"
    PVST = "PVST+"
    RAPID_PVST = "rapid-PVST+"


class GetSpanningTreeConfigurationMstp(TypedDict):
    region: Required[str]
    revision: Required[int]


class GetSpanningTreeConfiguration(TypedDict, total=False):
    MSTP: NotRequired[GetSpanningTreeConfigurationMstp]


class GetSpanningTreeItemItem(TypedDict):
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
    id: Required[int]
    vlans: Required[VLANIDMap]
    root_id: Required[MAC]
    root_priority: Required[int]
    bridge_id: Required[MAC]
    bridge_priority: Required[int]
    interfaces: Required[list[GetSpanningTreeItemItem]]


class GetSpanningTree(TypedDict, total=False):
    mode: Required[StpMode]
    configuration: NotRequired[GetSpanningTreeConfiguration]
    instances: Required[list[GetSpanningTreeItem]]


class IGetSpanningTree(BaseInterface):
    returns = GetSpanningTree
