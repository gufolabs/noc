# ---------------------------------------------------------------------
# IGetBGPPeerStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.bgp import BGPState
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import DictListParameter, IPParameter
from noc.core.interface.schema import Enum, defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IP


class GetBGPPeerStatus(TypedDict, total=False):
    """BGP peer connection status.

    Attributes:
        neighbor: peer address
        admin_status: desired state (True - start, False - stop)
        status: connection state: 1 - idle, 2 - connect, 3 - active, 4 - opensent, 5 - openconfirm, 6 - established (BGPState)
        table_version: routing table version
        status_duration: time in seconds in the current state
        last_error: last error message
    """

    neighbor: Required[IP]
    admin_status: Required[Annotated[bool, defaults(admin_status=True)]]
    status: Required[Annotated[int, Enum(BGPState)]]
    table_version: NotRequired[int]
    status_duration: NotRequired[int]
    last_error: NotRequired[str]


class IGetBGPPeerStatus(BaseInterface):
    """BGP peer connection status"""

    peers = DictListParameter(
        attrs={"peer": IPParameter(required=True)},
        required=False,
    )
    returns = list[GetBGPPeerStatus]


class BaseGetBGPPeerStatus[Q: BaseProfile = BaseProfile](BaseScript[list[GetBGPPeerStatus], Q]):
    """Get BGP peer connection status.

    Result is a list of peer connection states (BGP FSM state,
    admin state, status duration, last error).
    """

    def execute(
        self, *, peers: list[dict[str, Any]] | None = None, **kwargs: Any
    ) -> list[GetBGPPeerStatus]:
        return super().execute(peers=peers, **kwargs)

    def execute_snmp(
        self, *, peers: list[dict[str, Any]] | None = None, **kwargs: Any
    ) -> list[GetBGPPeerStatus]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetBGPPeerStatus
