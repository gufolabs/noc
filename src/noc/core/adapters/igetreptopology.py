# ---------------------------------------------------------------------
# IGetREPTopology
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC


class RepTopologyEdge(StrEnum):
    """REP topology edge priority.

    Attributes:
        PRI: primary edge
        SEC: secondary edge
    """

    PRI = "PRI"
    SEC = "SEC"


class RepTopologyRole(StrEnum):
    """REP topology roles (edge states).

    Attributes:
        OPEN: edge is open (forwarding)
        ALT: edge is in alternate (blocking) state
        FAIL: edge failed
    """

    OPEN = "OPEN"
    ALT = "ALT"
    FAIL = "FAIL"


class GetREPTopologyTopology(TypedDict, total=False):
    """REP topology node.

    Attributes:
        name: node name
        mac: node MAC address
        port: port name
        edge: edge priority (RepTopologyEdge)
        role: edge role/state (RepTopologyRole)
        edge_no_neighbor: true if the edge has no neighbor
        neighbor_number: neighbor number
        rev_neighbor_number: reverse neighbor number
    """

    name: Required[str]
    mac: Required[MAC]
    port: Required[str]
    edge: NotRequired[RepTopologyEdge]
    role: NotRequired[RepTopologyRole]
    edge_no_neighbor: Required[Annotated[bool, defaults(edge_no_neighbor=False)]]
    neighbor_number: Required[int]
    rev_neighbor_number: Required[int]


class GetREPTopology(TypedDict):
    """REP topology of a segment.

    Attributes:
        segment: segment number
        topology: list of topology nodes
    """

    segment: Required[int]
    topology: Required[list[GetREPTopologyTopology]]


class IGetREPTopology(BaseInterface):
    """
    Get REP topology information
    """

    returns = list[GetREPTopology]


class BaseGetREPTopology[Q: BaseProfile = BaseProfile](BaseScript[list[GetREPTopology], Q]):
    """Get REP (RSTP-based ring protocol) topology.

    Result is a list of segments with their ring topology nodes,
    edge roles and states.
    """

    def execute(self, **kwargs: Any) -> list[GetREPTopology]:
        return super().execute(**kwargs)

    interface = IGetREPTopology
