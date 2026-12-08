# ---------------------------------------------------------------------
# IGetFDPNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IfName


class GetFDPNeighborsItem(TypedDict):
    """FDP neighbor record.

    Attributes:
        device_id: remote device ID (hostname)
        local_interface: local interface
        remote_interface: remote interface
    """

    device_id: Required[str]
    local_interface: Required[IfName]
    remote_interface: Required[str]


class GetFDPNeighbors(TypedDict):
    """Script result: FDP neighbors of a local device.

    Attributes:
        device_id: local device ID (hostname)
        neighbors: list of neighbor records
    """

    device_id: Required[str]
    neighbors: Required[list[GetFDPNeighborsItem]]


class IGetFDPNeighbors(BaseInterface):
    """FDP neighbors."""

    returns = GetFDPNeighbors


class BaseGetFDPNeighbors[Q: BaseProfile = BaseProfile](BaseScript[GetFDPNeighbors, Q]):
    """Get FDP (Foundry Discovery Protocol) neighbors.

    Result contains the local device ID and its FDP neighbors.
    Discovery uses the result to build physical topology links.
    """

    def execute(self, **kwargs: Any) -> GetFDPNeighbors:
        return super().execute(**kwargs)

    interface = IGetFDPNeighbors
