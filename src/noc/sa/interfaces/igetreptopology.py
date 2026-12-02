# ---------------------------------------------------------------------
# IGetREPTopology
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults

from .types import MAC


class RepTopologyEdge(StrEnum):
    """REP topology edge priority"""

    PRI = "PRI"
    SEC = "SEC"


class RepTopologyRole(StrEnum):
    """REP topology roles"""

    OPEN = "OPEN"
    ALT = "ALT"
    FAIL = "FAIL"


class GetREPTopologyTopology(TypedDict, total=False):
    name: Required[str]
    mac: Required[MAC]
    port: Required[str]
    edge: NotRequired[RepTopologyEdge]
    role: NotRequired[RepTopologyRole]
    edge_no_neighbor: Required[Annotated[bool, defaults(edge_no_neighbor=False)]]
    neighbor_number: Required[int]
    rev_neighbor_number: Required[int]


class GetREPTopology(TypedDict):
    segment: Required[int]
    topology: Required[list[GetREPTopologyTopology]]


class IGetREPTopology(BaseInterface):
    """
    Get REP topology information
    """

    returns = list[GetREPTopology]
