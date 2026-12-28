# ---------------------------------------------------------------------
# IGetIPv6Neighbor - interface to query IPv6 neighbor cache
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import StringParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IfName, IPv6


class NeighborState(StrEnum):
    """IPv6 neighbor (NDP) states.

    Attributes:
        INCOMPLETE: address resolution in progress
        REACHABLE: reachability confirmed
        STALE: previously reachable, unconfirmed
        DELAY: waiting to send a probe
        PROBE: probing for reachability
    """

    INCOMPLETE = "incomplete"
    REACHABLE = "reachable"
    STALE = "stale"
    DELAY = "delay"
    PROBE = "probe"


class GetIPv6NeighborItem(TypedDict, total=False):
    """IPv6 neighbor (NDP cache) entry.

    Attributes:
        ip: neighbor IPv6 address
        mac: neighbor MAC address
        interface: interface the neighbor was learned on
        state: neighbor cache state (NeighborState)
    """

    ip: Required[IPv6]
    mac: NotRequired[MAC]
    interface: NotRequired[IfName]
    state: Required[NeighborState]


class IGetIPv6Neighbor(BaseInterface):
    """IPv6 neighbor table."""

    vrf = StringParameter(required=False)
    returns = list[GetIPv6NeighborItem]


class BaseGetIPv6Neighbor[Q: BaseProfile = BaseProfile](BaseScript[list[GetIPv6NeighborItem], Q]):
    """Get IPv6 neighbor table (NDP cache).

    Result is a list of IPv6 neighbors with their link-layer
    addresses, interfaces and ND state. Supports the "vrf" filter.
    """

    def execute(self, *, vrf: str | None = None, **kwargs: Any) -> list[GetIPv6NeighborItem]:
        return super().execute(vrf=vrf, **kwargs)

    def execute_cli(self, *, vrf: str | None = None, **kwargs: Any) -> list[GetIPv6NeighborItem]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetIPv6Neighbor
