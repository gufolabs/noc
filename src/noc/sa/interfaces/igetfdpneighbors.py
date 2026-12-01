# ---------------------------------------------------------------------
# IGetFDPNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import IfName


class GetFDPNeighborsItem(TypedDict):
    device_id: Required[str]
    local_interface: Required[IfName]
    remote_interface: Required[str]


class GetFDPNeighbors(TypedDict):
    device_id: Required[str]
    neighbors: Required[list[GetFDPNeighborsItem]]


class IGetFDPNeighbors(BaseInterface):
    returns = GetFDPNeighbors
