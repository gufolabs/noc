# ---------------------------------------------------------------------
# IGetIPv6Neighbor - interface to query IPv6 neighbor cache
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import StringParameter
from .types import MAC, IfName, IPv6


class NeighborState(StrEnum):
    """IPv6 neighbor states"""

    INCOMPLETE = "incomplete"
    REACHABLE = "reachable"
    STALE = "stale"
    DELAY = "delay"
    PROBE = "probe"


class GetIPv6NeighborItem(TypedDict, total=False):
    ip: Required[IPv6]
    mac: NotRequired[MAC]
    interface: NotRequired[IfName]
    state: Required[NeighborState]


class IGetIPv6Neighbor(BaseInterface):
    vrf = StringParameter(required=False)
    returns = list[GetIPv6NeighborItem]
