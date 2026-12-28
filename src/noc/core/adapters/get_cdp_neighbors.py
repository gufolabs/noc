# ---------------------------------------------------------------------
# IGetCDPNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IP, IfName


class GetCDPNeighborsItem(TypedDict, total=False):
    """CDP neighbor record.

    Attributes:
        device_id: remote device ID (hostname)
        local_interface: local interface
        remote_interface: remote interface
        remote_ip: remote device IP address
    """

    device_id: Required[str]
    local_interface: Required[IfName]
    remote_interface: Required[str]
    remote_ip: NotRequired[IP]


class GetCDPNeighbors(TypedDict):
    """Script result: CDP neighbors of a local device.

    Attributes:
        device_id: local device ID (hostname)
        neighbors: list of neighbor records
    """

    device_id: Required[str]
    neighbors: Required[list[GetCDPNeighborsItem]]


class IGetCDPNeighbors(BaseInterface):
    """CDP neighbors."""

    returns = GetCDPNeighbors


class BaseGetCDPNeighbors[Q: BaseProfile = BaseProfile](BaseScript[GetCDPNeighbors, Q]):
    """Get CDP (Cisco Discovery Protocol) neighbors.

    Result contains the local device ID and its CDP neighbors
    (remote device, interfaces, IP). Discovery uses the result to
    build physical topology links.
    """

    def execute(self, **kwargs: Any) -> GetCDPNeighbors:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> GetCDPNeighbors:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> GetCDPNeighbors:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetCDPNeighbors
