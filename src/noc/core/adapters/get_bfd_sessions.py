# ---------------------------------------------------------------------
# IGetBFDSessions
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

from .types import IP, IfName


class BfdState(StrEnum):
    """BFD session states.

    Attributes:
        UP: session is up
        DOWN: session is down
    """

    UP = "UP"
    DOWN = "DOWN"


class BfdClient(StrEnum):
    """BFD clients (protocols using the session).

    Attributes:
        L2: L2 client
        RSVP: RSVP-TE
        ISIS: IS-IS
        OSPF: OSPF
        BGP: BGP
        EIGRP: EIGRP
        PIM: PIM
        IFNET: interface (per-interface BFD)
        BFD: standalone (single discriminator) BFD
    """

    L2 = "L2"
    RSVP = "RSVP"
    ISIS = "ISIS"
    OSPF = "OSPF"
    BGP = "BGP"
    EIGRP = "EIGRP"
    PIM = "PIM"
    IFNET = "IFNET"
    BFD = "BFD"


class GetBFDSessions(TypedDict, total=False):
    """BFD session.

    Attributes:
        local_address: local (source) IP address
        remote_address: remote (destination) IP address
        local_interface: local interface
        local_discriminator: local BFD discriminator
        remote_discriminator: remote BFD discriminator
        state: session state (BfdState)
        clients: list of client protocols using the session (BfdClient)
        tx_interval: transmit interval in milliseconds
        multiplier: detection multiplier
        detect_time: detection time in milliseconds
    """

    local_address: NotRequired[IP]
    remote_address: Required[IP]
    local_interface: Required[IfName]
    local_discriminator: Required[int]
    remote_discriminator: Required[int]
    state: Required[BfdState]
    clients: Required[list[BfdClient]]
    tx_interval: Required[int]
    multiplier: Required[int]
    detect_time: Required[int]


class IGetBFDSessions(BaseInterface):
    """BFD session states."""

    returns = list[GetBFDSessions]


class BaseGetBFDSessions[Q: BaseProfile = BaseProfile](BaseScript[list[GetBFDSessions], Q]):
    """Get BFD (Bidirectional Forwarding Detection) sessions.

    Result is a list of BFD sessions with local/remote discriminators,
    state, client protocols and timing parameters.
    """

    def execute(self, **kwargs: Any) -> list[GetBFDSessions]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetBFDSessions]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetBFDSessions
