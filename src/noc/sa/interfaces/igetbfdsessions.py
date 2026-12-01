# ---------------------------------------------------------------------
# IGetBFDSessions
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import IP, IfName


class BfdState(StrEnum):
    """BFD session states"""

    UP = "UP"
    DOWN = "DOWN"


class BfdClient(StrEnum):
    """BFD clients (protocols using the session)"""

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
    returns = list[GetBFDSessions]
