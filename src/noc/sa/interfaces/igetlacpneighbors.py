# ---------------------------------------------------------------------
# IGetLACPNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import MAC, IfName


class GetLACPNeighborsBundle(TypedDict):
    interface: Required[IfName]
    local_port_id: Required[int]
    remote_system_id: Required[MAC]
    remote_port_id: Required[int]


class GetLACPNeighbors(TypedDict):
    lag_id: Required[int]
    interface: Required[IfName]
    system_id: Required[MAC]
    bundle: Required[list[GetLACPNeighborsBundle]]


class IGetLACPNeighbors(BaseInterface):
    returns = list[GetLACPNeighbors]
