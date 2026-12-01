# ---------------------------------------------------------------------
# IGetCDPNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import IP, IfName


class GetCDPNeighborsItem(TypedDict, total=False):
    device_id: Required[str]
    local_interface: Required[IfName]
    remote_interface: Required[str]
    remote_ip: NotRequired[IP]


class GetCDPNeighbors(TypedDict):
    device_id: Required[str]
    neighbors: Required[list[GetCDPNeighborsItem]]


class IGetCDPNeighbors(BaseInterface):
    returns = GetCDPNeighbors
